from __future__ import annotations
import datetime as dt
import json
import os
import re
import urllib.parse
from collections import Counter
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from .common import HTTP, ProviderError, clean_text, integer, numeric, safe_url, safe_xml, utc_now

GITHUB = "https://api.github.com"
LC = "https://leetcode.com/graphql"
KAGGLE = "https://www.kaggle.com/api/v1"
DAYS = 365

def gh_token():
    # The workflow's repository-limited token; never accept a personal PAT from chat/config.
    return os.getenv("GITHUB_TOKEN") or None

def github_profile_data(user: dict, repos: list, username: str) -> dict:
    if user.get("login", "").casefold() != username.casefold() or not isinstance(repos, list):
        raise ProviderError("GitHub identity mismatch")
    owned = []
    seen_ids=set()
    for row in repos:
        if not isinstance(row, dict):
            raise ProviderError("Unexpected GitHub repository record")
        if row.get("private") is not False or row.get("owner", {}).get("login", "").casefold() != username.casefold():
            continue
        ident=integer(row.get("id"),"repository ID")
        if ident in seen_ids: raise ProviderError("Duplicate GitHub repository")
        seen_ids.add(ident)
        owned.append(row)
    public_count = integer(user.get("public_repos"), "public repos")
    if len(owned) != public_count:
        raise ProviderError("GitHub repository list incomplete")
    originals = [r for r in owned if r.get("fork") is False]
    forks = [r for r in owned if r.get("fork") is True]
    if len(originals) + len(forks) != len(owned):
        raise ProviderError("Unknown repository fork flag")
    language = Counter(clean_text(r["language"], 60) for r in originals if r.get("language"))
    return {
        "public_repositories": public_count, "original_repositories": len(originals),
        "forked_repositories": len(forks), "followers": integer(user.get("followers"), "followers"),
        "following": integer(user.get("following"), "following"),
        "stars_received_originals": sum(integer(r.get("stargazers_count"), "stars") for r in originals),
        "forks_received_originals": sum(integer(r.get("forks_count"), "forks") for r in originals),
        "languages": dict(sorted(language.items(), key=lambda kv: (-kv[1], kv[0]))),
        "no_primary_language": len(originals) - sum(language.values()),
        "archived_public_repositories": sum(r.get("archived") is True for r in owned),
    }

def github_profile(http: HTTP, cfg: dict) -> dict:
    username = cfg["github"]
    auth = {"token": gh_token()}
    user = http.json(f"{GITHUB}/users/{username}", **auth)
    repos = []
    for page in range(1, 11):
        result = http.json(f"{GITHUB}/users/{username}/repos?per_page=100&type=owner&page={page}", **auth)
        if not isinstance(result, list):
            raise ProviderError("Unexpected repository response")
        repos.extend(result)
        if len(result) < 100:
            break
    else:
        raise ProviderError("Repository pagination limit reached")
    return github_profile_data(user, repos, username)

class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells = {}
        self.tips = {}
        self.current = None
        self.parts = []
        self.header = False
        self.head_parts = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and a.get("data-date") and "ContributionCalendar-day" in a.get("class", "") and a.get("id"):
            self.cells[a["id"]] = a["data-date"]
        if tag == "tool-tip" and a.get("for"):
            self.current = a["for"]
            self.parts = []
        if tag == "h2" and a.get("id") == "js-contribution-activity-description":
            self.header = True

    def handle_data(self, data):
        if self.current is not None:
            self.parts.append(data)
        if self.header:
            self.head_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.current is not None:
            self.tips[self.current] = " ".join(" ".join(self.parts).split())
            self.current = None
        if tag == "h2" and self.header:
            self.header = False

def calendar_data(days: dict, expected: int | None = None) -> dict:
    if not 300 <= len(days) <= 371:
        raise ProviderError("Calendar range incomplete")
    sorted_days = sorted(days.items())
    parsed = [dt.date.fromisoformat(k) for k, _ in sorted_days]
    if any((b-a).days != 1 for a,b in zip(parsed, parsed[1:])):
        raise ProviderError("Calendar contains missing dates")
    counts = [integer(v, "contribution count") for _, v in sorted_days]
    if expected is not None and sum(counts) != expected:
        raise ProviderError("Calendar total does not match source")
    longest = current = 0
    for n in counts:
        current = current + 1 if n > 0 else 0
        longest = max(longest, current)
    # Report trailing streak ending at the final calendar date; not a misleading "live" streak.
    return {"from": sorted_days[0][0], "to": sorted_days[-1][0], "total": sum(counts),
            "active_days": sum(n > 0 for n in counts), "longest_streak": longest,
            "ending_streak": current, "most_active_day": max(counts),
            "days": dict(sorted_days)}

def parse_github_calendar(raw: bytes) -> dict:
    parser = CalendarParser()
    parser.feed(raw.decode("utf-8"))
    days = {}
    for ident, day in parser.cells.items():
        tip = parser.tips.get(ident)
        if tip is None:
            raise ProviderError("Contribution tooltip missing")
        match = re.match(r"^(No|[0-9,]+) contribution(?:s)?\b", tip, re.I)
        if not match:
            raise ProviderError("Unrecognised contribution tooltip")
        n = 0 if match.group(1).lower() == "no" else int(match.group(1).replace(",", ""))
        if day in days:
            raise ProviderError("Duplicate calendar day")
        days[day] = n
    header = re.search(r"([\d,]+)\s+contributions?\b", " ".join(parser.head_parts), re.I)
    if not header:
        raise ProviderError("Missing public calendar total")
    return calendar_data(days, int(header.group(1).replace(",", "")))

GH_QUERY = """query($login:String!) {
 user(login:$login){login contributionsCollection {
  contributionCalendar {totalContributions weeks{contributionDays{date contributionCount}}}
  totalCommitContributions totalPullRequestContributions totalIssueContributions
  totalPullRequestReviewContributions totalRepositoryContributions restrictedContributionsCount
 }}}
"""

def github_graphql_data(value: dict, username: str) -> tuple[dict, dict]:
    user = value["data"]["user"]
    if user["login"].casefold() != username.casefold():
        raise ProviderError("GitHub GraphQL identity mismatch")
    collection = user["contributionsCollection"]
    cal = collection["contributionCalendar"]
    days = {}
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            if day["date"] in days:
                raise ProviderError("Duplicate GitHub date")
            days[day["date"]] = day["contributionCount"]
    calendar = calendar_data(days, integer(cal["totalContributions"], "calendar total"))
    types = {key: integer(collection[field], field) for key, field in {
        "commits":"totalCommitContributions","pull_requests":"totalPullRequestContributions",
        "issues":"totalIssueContributions","reviews":"totalPullRequestReviewContributions",
        "repositories_created":"totalRepositoryContributions","restricted_aggregate":"restrictedContributionsCount"
    }.items()}
    types["from"] = calendar["from"]; types["to"] = calendar["to"]
    return calendar, types

def github_activity(http: HTTP, cfg: dict) -> dict:
    username = cfg["github"]
    if gh_token():
        try:
            result = http.json(f"{GITHUB}/graphql", payload={"query": GH_QUERY, "variables":{"login":username}}, token=gh_token())
            cal, types = github_graphql_data(result, username)
            return {"github-calendar": ("GitHub GraphQL contributionCalendar (visible aggregates)", cal),
                    "github-types": ("GitHub GraphQL contributionsCollection (visible aggregates)", types)}
        except (ProviderError, KeyError, TypeError, ValueError):
            print("GitHub GraphQL unavailable; attempting public calendar only.")
    raw = http.get(f"https://github.com/users/{username}/contributions")
    return {"github-calendar": ("GitHub public contribution calendar", parse_github_calendar(raw))}

LC_QUERY = """query($username:String!){
 matchedUser(username:$username){username submitStatsGlobal {
  acSubmissionNum{difficulty count submissions} totalSubmissionNum{difficulty count submissions}
 } badges{name}}
 userContestRanking(username:$username){attendedContestsCount rating globalRanking totalParticipants topPercentage}
 allQuestionsCount{difficulty count}
}"""
LC_HISTORY_QUERY = """query($username:String!,$year:Int!,$prior:Int!){
 matchedUser(username:$username){username current:userCalendar(year:$year){totalActiveDays streak submissionCalendar}
 previous:userCalendar(year:$prior){totalActiveDays streak submissionCalendar}}
 userContestRankingHistory(username:$username){attended rating ranking contest{startTime}}
}"""

def leetcode_data(value: dict, username: str) -> dict:
    data = value["data"]; user = data["matchedUser"]
    if user["username"].casefold() != username.casefold():
        raise ProviderError("LeetCode identity mismatch")
    stats = user["submitStatsGlobal"]
    accepted = {r["difficulty"]:r for r in stats["acSubmissionNum"]}
    attempts = {r["difficulty"]:r for r in stats["totalSubmissionNum"]}
    available = {r["difficulty"]:integer(r["count"], "question total") for r in data["allQuestionsCount"]}
    result = {}
    for diff in ("All","Easy","Medium","Hard"):
        r = accepted[diff]; t = attempts[diff]
        solved = integer(r["count"], "solved"); attempted = integer(t["count"], "attempted")
        ac = integer(r["submissions"], "accepted submissions"); submissions = integer(t["submissions"], "submissions")
        if not solved <= attempted <= available[diff] or not ac <= submissions or solved > ac:
            raise ProviderError("Inconsistent LeetCode counts")
        result[diff.lower()] = {"solved":solved,"attempted":attempted,"available":available[diff],"accepted_submissions":ac,"submissions":submissions}
    for field in result["all"]:
        if result["all"][field] != sum(result[d][field] for d in ("easy","medium","hard")):
            raise ProviderError("LeetCode difficulty totals disagree")
    output = {"difficulty":result,"badge_count":len(user.get("badges") or []),
              "badge_names":sorted(set(clean_text(b["name"],100) for b in user.get("badges") or []))}
    contest = data.get("userContestRanking")
    if contest is not None:
        output["contest"] = {"attended":integer(contest["attendedContestsCount"], "contests"),
                             "rating":round(numeric(contest["rating"], "contest rating"), 2),
                             "global_rank":integer(contest["globalRanking"], "rank"),
                             "participants":integer(contest["totalParticipants"], "participants"),
                             "top_percent":numeric(contest["topPercentage"], "top percent")}
        if output["contest"]["global_rank"] > output["contest"]["participants"] or output["contest"]["top_percent"] > 100:
            raise ProviderError("Invalid contest rank")
    return output

def leetcode_main(http: HTTP, cfg: dict) -> dict:
    value = http.json(LC, payload={"query": LC_QUERY,"variables":{"username":cfg["leetcode"]}})
    return leetcode_data(value, cfg["leetcode"])

def leetcode_history_data(value: dict, username: str, on_date: dt.date) -> dict:
    d = value["data"]; user = d["matchedUser"]
    if user["username"].casefold() != username.casefold():
        raise ProviderError("LeetCode history identity mismatch")
    from_day = on_date - dt.timedelta(days=364)
    counts = {}
    for key, year in (("current",on_date.year), ("previous",on_date.year-1)):
        cal = user[key]
        entries = json.loads(cal["submissionCalendar"])
        if not isinstance(entries, dict):
            raise ProviderError("Invalid submission calendar")
        annual_days=set()
        active_days=0
        for timestamp,n in entries.items():
            stamp = dt.datetime.fromtimestamp(int(timestamp), dt.timezone.utc).date()
            n = integer(n,"daily submissions")
            if stamp.year!=year or stamp>on_date or stamp in annual_days:
                raise ProviderError("Invalid date in annual LeetCode calendar")
            annual_days.add(stamp)
            active_days+=int(n>0)
            if from_day <= stamp <= on_date:
                if stamp.isoformat() in counts:
                    raise ProviderError("Duplicate LeetCode day")
                counts[stamp.isoformat()] = n
        if integer(cal.get("totalActiveDays"),"annual active days")!=active_days:
            raise ProviderError("LeetCode annual active-day count does not match calendar")
    dates = [(from_day + dt.timedelta(days=i)).isoformat() for i in range(365)]
    continuous = {day:counts.get(day,0) for day in dates}
    hist = []
    for item in d.get("userContestRankingHistory") or []:
        if item.get("attended") is not True:
            continue
        stamp = dt.datetime.fromtimestamp(integer(item["contest"]["startTime"],"contest timestamp"),dt.timezone.utc).date().isoformat()
        hist.append({"date":stamp,"rating":round(numeric(item["rating"],"rating"),2),"rank":integer(item["ranking"],"rank")})
    hist.sort(key=lambda x:x["date"])
    return {"from": dates[0],"to":dates[-1],"active_days":sum(n>0 for n in continuous.values()),"submissions":sum(continuous.values()),
            "days":continuous,"contests":hist}

def leetcode_history(http: HTTP,cfg:dict,today:dt.date|None=None) -> dict:
    today=today or utc_now().date()
    value=http.json(LC,payload={"query":LC_HISTORY_QUERY,"variables":{"username":cfg["leetcode"],"year":today.year,"prior":today.year-1}})
    return leetcode_history_data(value,cfg["leetcode"],today)

class PlainHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style","pre","code"):
            self.skip+=1
    def handle_endtag(self,tag):
        if tag in ("script","style","pre","code") and self.skip:
            self.skip-=1
    def handle_data(self,data):
        if not self.skip:
            self.parts.append(data)

def rss_data(raw:bytes,cfg:dict)->dict:
    root=safe_xml(raw); ch=root.find("channel")
    if root.tag!="rss" or ch is None:
        raise ProviderError("Unexpected RSS document")
    safe_url(ch.findtext("link",""),{"supernova.hashnode.dev"})
    items=[]; seen=set()
    for item in ch.findall("item"):
        link=safe_url(item.findtext("link",""),{"supernova.hashnode.dev"})
        if link in seen:
            continue
        seen.add(link)
        title=clean_text(item.findtext("title",""))
        published=parsedate_to_datetime(item.findtext("pubDate","")).date().isoformat()
        tags=sorted(set(clean_text(c.text,80) for c in item.findall("category") if c.text))
        entry={"title":title,"url":link,"published":published,"tags":tags}
        body=item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded")
        if body:
            parser=PlainHTML();parser.feed(body)
            words=len(re.findall(r"\b[\w'-]+\b"," ".join(parser.parts)))
            if words:
                entry["estimated_minutes"]=max(1,(words+199)//200)
        items.append(entry)
    # Empty feeds are possible, but do not overwrite a previously valid nonempty publication on a transient change.
    if not items:
        raise ProviderError("No articles in feed")
    items.sort(key=lambda x:(x["published"],x["url"]),reverse=True)
    tag_counts=Counter(t.casefold() for item in items for t in item["tags"])
    original={t.casefold():t for item in reversed(items) for t in item["tags"]}
    return {"feed_articles":len(items),"unique_tags":len(tag_counts),"latest_published":items[0]["published"],
            "top_tags":[{"tag":original[tag],"articles":count} for tag,count in sorted(tag_counts.items(),key=lambda kv:(-kv[1],kv[0]))[:8]],
            "articles":items[:max(1,min(20,int(cfg["max_articles"])))]}

def hashnode(http:HTTP,cfg:dict)->dict:
    return rss_data(http.get(cfg["rss"]),cfg)

class ProfileMeta(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.tags={}
    def handle_starttag(self,tag,attrs):
        if tag=="meta":
            a=dict(attrs)
            if a.get("name") and a.get("content"):
                self.tags[a["name"]]=a["content"]

def kaggle_profile_data(raw:bytes)->dict:
    meta=ProfileMeta();meta.feed(raw.decode("utf-8"))
    desc=meta.tags.get("description","")
    if not desc.startswith("Kaggle profile for "):
        raise ProviderError("Could not verify Kaggle profile page")
    return {"public_profile_available":True}

def kaggle_identity(http:HTTP,cfg:dict)->dict:
    return kaggle_profile_data(http.get(cfg["links"]["kaggle"]))

def kaggle_listing_data(records:list, username:str, kind:str)->dict:
    if not isinstance(records,list):
        raise ProviderError("Unexpected Kaggle listing")
    unique={}
    for item in records:
        if not isinstance(item,dict):
            raise ProviderError("Invalid Kaggle item")
        ref=item.get("ref")
        if not isinstance(ref,str) or "/" not in ref or ref.split("/",1)[0].casefold()!=username.casefold():
            raise ProviderError("Kaggle owner filter not honoured")
        if item.get("isPrivate") is True or item.get("private") is True:
            raise ProviderError("Non-public Kaggle item")
        if ref in unique:
            raise ProviderError("Duplicate Kaggle item")
        unique[ref]=item
    data={"public_count":len(unique),"listing":kind}
    if unique:
        for key,label in (("voteCount","votes"),("downloadCount","downloads"),("viewCount","views")):
            if all(type(item.get(key)) is int and item[key]>=0 for item in unique.values()):
                data[label]=sum(item[key] for item in unique.values())
    return data

def kaggle_listing(http:HTTP,cfg:dict, kind:str)->dict:
    username=cfg["kaggle"]
    endpoint="datasets/list" if kind=="datasets" else "kernels/list"
    records=[]
    # Public anonymous listing only. If kernels requires sign-in, keep cache and report no metric.
    # Dataset endpoint returns pages of up to 20; continue to an empty page for complete totals.
    for page in range(1,21):
        url=f"{KAGGLE}/{endpoint}?user={username}&page={page}"
        rows=http.json(url)
        if not isinstance(rows,list):
            raise ProviderError("Unexpected Kaggle response")
        if not rows:
            break
        records.extend(rows)
    else:
        raise ProviderError("Kaggle listing too large to verify")
    return kaggle_listing_data(records,username,kind)
