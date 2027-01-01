import datetime as dt
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import collectors as c, update_profile as u
from scripts.common import ROOT, ProviderError, safe_url, safe_xml, save_snapshot, markdown
from scripts.render import managed_replace, render_all, validate_managed_boundaries
from scripts.validate import validate, validate_svg, validate_visual_readme


def dates():
    start=dt.date(2025,1,1)
    return {(start+dt.timedelta(days=i)).isoformat(): (2 if i in [0,1,364] else 0) for i in range(365)}


class CollectorsTest(unittest.TestCase):
    def test_github_public_only(self):
        user=dict(login="example", public_repos=2, followers=3, following=4)
        repo=dict(id=1,owner={"login":"example"},private=False,fork=False,language="Python",stargazers_count=2,forks_count=1)
        result=c.github_profile_data(user,[repo,dict(repo,id=2,fork=True),dict(repo,id=3,private=True)],"Example")
        self.assertEqual(result["languages"],{"Python":1})
        self.assertEqual(result["stars_received_originals"],2)
        self.assertEqual(result["public_repositories"],2)
        with self.assertRaises(ProviderError): c.github_profile_data(user,[repo],"example")
        with self.assertRaises(ProviderError): c.github_profile_data(user,[repo,dict(repo)],"example")

    def test_calendar_counts(self):
        data=c.calendar_data(dates(),6)
        self.assertEqual((data["total"],data["active_days"],data["longest_streak"],data["ending_streak"]),(6,3,2,1))
        with self.assertRaises(ProviderError): c.calendar_data(dates(),7)
        missing=dates()
        del missing["2025-02-01"]
        with self.assertRaises(ProviderError): c.calendar_data(missing)

    def test_calendar_html(self):
        raw='<h2 id="js-contribution-activity-description">6 contributions in the last year</h2>'
        for i,(day,n) in enumerate(dates().items()):
            raw+=f'<td class="ContributionCalendar-day" id="d{i}" data-date="{day}"></td><tool-tip for="d{i}">{n or "No"} contributions</tool-tip>'
        self.assertEqual(c.parse_github_calendar(raw.encode())["total"],6)
        with self.assertRaises(ProviderError): c.parse_github_calendar(raw.replace('for="d10"','for="wrong"').encode())

    def test_graphql_aggregate(self):
        collection={"contributionCalendar":{"totalContributions":6,"weeks":[{"contributionDays":[{"date":d,"contributionCount":n} for d,n in dates().items()]}]}}
        collection.update({k:1 for k in ["totalCommitContributions","totalPullRequestContributions","totalIssueContributions","totalPullRequestReviewContributions","totalRepositoryContributions","restrictedContributionsCount"]})
        cal,types=c.github_graphql_data({"data":{"user":{"login":"example","contributionsCollection":collection}}},"example")
        self.assertEqual(cal["total"],6)
        self.assertEqual(types["restricted_aggregate"],1)
        self.assertNotIn("repository",types)

    def test_leetcode_counts(self):
        def rows(total,individual,sub=False):
            return [dict(difficulty=k,count=v,**({"submissions":2*v} if sub else {})) for k,v in zip(["All","Easy","Medium","Hard"],[total,*individual])]
        user={"username":"example","submitStatsGlobal":{"acSubmissionNum":rows(6,[1,2,3],True),"totalSubmissionNum":rows(9,[2,3,4],True)},"badges":[{"name":"Test badge"}]}
        data={"data":{"matchedUser":user,"allQuestionsCount":rows(15,[5,5,5]),"userContestRanking":None}}
        result=c.leetcode_data(data,"example")
        self.assertEqual(result["difficulty"]["all"]["solved"],6)
        self.assertEqual(result["badge_count"],1)
        user["submitStatsGlobal"]["acSubmissionNum"][0]["count"]=7
        with self.assertRaises(ProviderError): c.leetcode_data(data,"example")

    def test_leetcode_history(self):
        stamp=str(int(dt.datetime(2026,1,1,tzinfo=dt.timezone.utc).timestamp()))
        data={"data":{"matchedUser":{"username":"example","current":{"submissionCalendar":json.dumps({stamp:2}),"totalActiveDays":1},"previous":{"submissionCalendar":"{}","totalActiveDays":0}},"userContestRankingHistory":[]}}
        result=c.leetcode_history_data(data,"example",dt.date(2026,1,1))
        self.assertEqual(len(result["days"]),365)
        self.assertEqual(result["submissions"],2)
        data["data"]["matchedUser"]["previous"]["submissionCalendar"]=json.dumps({stamp:2})
        with self.assertRaises(ProviderError): c.leetcode_history_data(data,"example",dt.date(2026,1,1))

    def test_leetcode_rejects_unverified_zero_calendar(self):
        data={"data":{"matchedUser":{"username":"example","current":{"submissionCalendar":"{}","totalActiveDays":3},"previous":{"submissionCalendar":"{}","totalActiveDays":0}},"userContestRankingHistory":[]}}
        with self.assertRaises(ProviderError): c.leetcode_history_data(data,"example",dt.date(2026,1,1))

    def test_rss_public_feed(self):
        raw=b'<rss><channel><link>https://supernova.hashnode.dev</link><item><title>Test &amp; title</title><link>https://supernova.hashnode.dev/test</link><pubDate>Fri, 01 Jan 2027 00:00:00 GMT</pubDate><category>AI</category></item></channel></rss>'
        result=c.rss_data(raw,{"max_articles":5})
        self.assertEqual(result["feed_articles"],1)
        self.assertEqual(result["unique_tags"],1)
        with self.assertRaises(ProviderError): c.rss_data(raw.replace(b'https://supernova.hashnode.dev/test',b'https://example.org/test'),{"max_articles":5})
        with self.assertRaises(ProviderError): c.rss_data(b'<rss><channel><link>https://supernova.hashnode.dev</link></channel></rss>',{"max_articles":5})

    def test_kaggle_zero_not_failure(self):
        self.assertEqual(c.kaggle_listing_data([],"example","datasets")["public_count"],0)
        result=c.kaggle_listing_data([{"ref":"example/test","voteCount":3}],"example","datasets")
        self.assertEqual(result["votes"],3)
        with self.assertRaises(ProviderError): c.kaggle_listing_data([{"ref":"other/test"}],"example","datasets")
        with self.assertRaises(ProviderError): c.kaggle_listing_data({"error":"not authorized"},"example","datasets")


class PipelineTest(unittest.TestCase):
    def test_timestamp_stability(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.assertTrue(save_snapshot(root,"test","source",{"count":1},"2026-01-01"))
            p=root/"data/snapshots/test.json";original=p.read_bytes()
            self.assertFalse(save_snapshot(root,"test","source",{"count":1},"2026-01-02"))
            self.assertEqual(p.read_bytes(),original)
            self.assertTrue(save_snapshot(root,"test","source",{"count":2},"2026-01-02"))
            self.assertNotEqual(p.read_bytes(),original)

    def test_outage_retains_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); shutil.copytree(ROOT/"config",root/"config")
            save_snapshot(root,"leetcode","test",{"count":1},"2026-01-01")
            p=root/"data/snapshots/leetcode.json";original=p.read_bytes()
            with patch.object(u,"one",side_effect=ProviderError("HTTP 401")):
                self.assertEqual(u.collect(root,["leetcode"]),["leetcode"])
            self.assertEqual(p.read_bytes(),original)

    def test_missing_source_not_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/"config",root/"config")
            with patch.object(u,"one",side_effect=ProviderError("HTTP 401")):
                self.assertEqual(u.collect(root,["kaggle-notebooks"]),["kaggle-notebooks"])
            self.assertFalse((root/"data/snapshots/kaggle-notebooks.json").exists())

    def test_managed_scope(self):
        content="Keep this\n<!-- KINETIC:START test -->\nold\n<!-- KINETIC:END test -->\nKeep this too"
        self.assertEqual(managed_replace(content,"test","new"),content.replace("\nold\n","\n\nnew\n\n"))
        with self.assertRaises(ProviderError): managed_replace(content,"absent","new")
        with self.assertRaises(ProviderError): managed_replace(content+content,"test","new")

    def test_overlapping_markers_rejected_before_write(self):
        content=(ROOT/"README.md").read_text()
        broken=content.replace("<!-- KINETIC:END skills -->","").replace("<!-- KINETIC:START activity -->","<!-- KINETIC:START activity --><!-- KINETIC:END skills -->")
        with self.assertRaises(ProviderError): validate_managed_boundaries(broken)

    def test_charts_expose_text_and_accessible_motion(self):
        content=(ROOT/"README.md").read_text()
        validate_visual_readme(content)
        self.assertIn("Highest recorded rating",content)
        self.assertIn("Languages &amp; scientific computing",content)
        self.assertIn(content.count("<details>"),(5,6))
        for theme in ["light","dark"]:
            for mobile in ["","-mobile"]:
                for panel,animation in [("hero","rover-sweep"),("ticker","ticker-drift"),("workflow","phase"),("journey","career-progress")]:
                    svg=(ROOT/"assets"/theme/f"folio-{panel}{mobile}.svg").read_text()
                    self.assertIn("prefers-reduced-motion:reduce",svg)
                    self.assertIn("animation:none!important",svg)
                    self.assertRegex(svg,rf"animation:{animation} [0-9.]+s [a-z-]+ infinite")
                    self.assertIn("<desc id=\"desc\">",svg)
        self.assertIn("Public activity highlights:",content)
        self.assertIn("How I work:",content)
        self.assertIn("Experience and direction:",content)
        with self.assertRaises(ProviderError):validate_visual_readme(content+"\nUndesigned paragraph")
        with self.assertRaises(ProviderError):validate_visual_readme(content.replace("./assets/light/folio-hero.svg","https://example.com/hero.svg",1))

    def test_independent_analytics_and_canonical_links(self):
        content=(ROOT/"README.md").read_text()
        for label in ("GitHub contribution analytics","LeetCode performance analytics","Kaggle activity","Supernova publication analytics"):
            self.assertIn(f"<summary><b>{label}</b></summary>",content)
        self.assertIn('https://kalpesh-18.github.io/portfolio/',content)
        self.assertIn('https://doi.org/10.1201/9781003430421-78',content)
        self.assertNotIn('>\n<picture>',content.split('<!-- KINETIC:END intro -->')[0])
        self.assertIn('Kalpesh Ahire',content)

    def test_writing_archive_and_feed_outage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo";shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns(".git","__pycache__"))
            path=root/"data/snapshots/supernova.json";snap=json.loads(path.read_text())
            snap["data"]["articles"].reverse()
            path.write_text(json.dumps(snap));render_all(root);validate(root)
            content=(root/"README.md").read_text()
            latest=max(snap["data"]["articles"],key=lambda item:item["published"])
            writing=content.split("<!-- KINETIC:START supernova -->")[1].split("<!-- KINETIC:END supernova -->")[0]
            self.assertIn(latest["url"],writing.split("<details>")[0])
            if len(snap["data"]["articles"])>1:self.assertIn("Earlier writing",writing)
            path.unlink();render_all(root);validate(root)
            content=(root/"README.md").read_text()
            self.assertNotIn("Earlier writing",content)
            self.assertIn("RSS feed unavailable",content)

    def test_visible_metrics_update(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo";shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns(".git","__pycache__"))
            path=root/"data/snapshots/github-profile.json";s=json.loads(path.read_text())
            s["data"]["original_repositories"]+=1
            path.write_text(json.dumps(s))
            old=(root/"assets/dark/folio-activity.svg").read_bytes()
            render_all(root);validate(root)
            self.assertNotEqual(old,(root/"assets/dark/folio-activity.svg").read_bytes())
            self.assertIn(f'{s["data"]["original_repositories"]} original public repositories',(root/"README.md").read_text())

    def test_unavailable_metrics_not_fabricated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo";shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns(".git","__pycache__"))
            (root/"data/snapshots/kaggle-notebooks.json").unlink(missing_ok=True)
            render_all(root);validate(root)
            self.assertIn("Public notebooks: N/A",(root/"README.md").read_text())

    def test_refresh_publishes_only_default_branch(self):
        text=(ROOT/".github/workflows/kinetic-profile-update.yml").read_text()
        self.assertIn("github.ref == format('refs/heads/{0}', github.event.repository.default_branch)",text)
        self.assertIn("Dry-run completed",text)

    def test_unsafe_xml_encoding(self):
        with self.assertRaises(ProviderError): safe_xml('<!DOCTYPE a [<!ENTITY x "x">]><a>&x;</a>'.encode("utf-16"))

    def test_escape_and_urls(self):
        self.assertIn("&lt;",markdown("<script>"))
        for url in ["http://github.com","https://example.org","https://user:pass@github.com","https://github.com:99"]:
            with self.assertRaises(ProviderError): safe_url(url,{"github.com"})
        with self.assertRaises(ProviderError): safe_xml(b'<!DOCTYPE a [<!ENTITY b SYSTEM "file:///etc/passwd">]><a>&b;</a>')

    def test_svg_active_content_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"test.svg"
            for item in ['<script>bad</script>','<rect onload="bad" />','<rect href="https://example.org"/>','<style>@import "external";</style>']:
                f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20">{item}</svg>')
                with self.assertRaises(ProviderError): validate_svg(f)

    def test_deterministic_render_and_validate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo"
            shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns(".git","__pycache__"))
            render_all(root);validate(root)
            files=[root/"README.md",*(root/"assets/light").glob("*.svg"),*(root/"assets/dark").glob("*.svg")]
            first={str(p):p.read_bytes() for p in files}
            render_all(root);validate(root)
            self.assertEqual(first,{str(p):p.read_bytes() for p in files})

    def test_workflow_guards(self):
        text=(ROOT/".github/workflows/kinetic-profile-update.yml").read_text()
        self.assertIn("17 0 * * *",text)
        self.assertIn("contents: write",text)
        self.assertIn("persist-credentials: false",text)
        self.assertIn("inputs.publish == true",text)
        self.assertNotIn("pull_request:",text)
        self.assertNotIn("--force",text)
        self.assertRegex(text,r"actions/checkout@[a-f0-9]{40}")
        self.assertRegex(text,r"actions/setup-python@[a-f0-9]{40}")


if __name__=="__main__":
    unittest.main()
