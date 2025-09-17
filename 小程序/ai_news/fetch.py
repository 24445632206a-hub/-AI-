import hashlib
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional, Set, Callable

import feedparser
from dateutil import parser as date_parser
import pytz

# 可选翻译：优先 Google，其次 MyMemory，失败则回原文
try:
	from deep_translator import GoogleTranslator, MyMemoryTranslator
	def translate_zh(text: str) -> str:
		if not text:
			return text
		try:
			return GoogleTranslator(source='auto', target='zh-CN').translate(text)
		except Exception:
			try:
				return MyMemoryTranslator(source='auto', target='zh-CN').translate(text)
			except Exception:
				return text
except Exception:
	def translate_zh(text: str) -> str:
		return text


@dataclass
class NewsItem:
	Source: str
	Title: str
	Link: str
	Published: datetime
	Summary: str


def _parse_entry_datetime(entry: Dict[str, Any]) -> Optional[datetime]:
	candidates: List[str] = [
		"published",
		"updated",
		"pubDate",
	]
	for key in candidates:
		value = entry.get(key)
		if not value:
			continue
		try:
			dt = date_parser.parse(value)
			if dt.tzinfo is None:
				dt = dt.replace(tzinfo=timezone.utc)
			return dt.astimezone(timezone.utc)
		except Exception:
			continue
	for key in ["published_parsed", "updated_parsed"]:
		struct_time = entry.get(key)
		if struct_time:
			try:
				dt = datetime(*struct_time[:6], tzinfo=timezone.utc)
				return dt
			except Exception:
				pass
	return None


def _hash_key(title: str, link: str) -> str:
	sha = hashlib.sha256()
	sha.update((title or "").encode("utf-8"))
	sha.update((link or "").encode("utf-8"))
	return sha.hexdigest()


def fetch_sources(
	sources: List[Dict[str, str]],
	days: int = 1,
	max_items_per_source: Optional[int] = None,
) -> List[NewsItem]:
	now_utc = datetime.now(timezone.utc)
	cutoff = now_utc - timedelta(days=days)

	seen: Set[str] = set()
	items: List[NewsItem] = []

	for src in sources:
		name = src.get("name", "Unknown")
		url = src.get("url")
		if not url:
			continue
		feed = feedparser.parse(url)
		entries = feed.entries or []
		count_added = 0
		for entry in entries:
			title = getattr(entry, "title", "").strip()
			link = getattr(entry, "link", "").strip()
			summary = getattr(entry, "summary", "").strip()
			published = _parse_entry_datetime(entry) or now_utc

			if published < cutoff:
				continue

			key = _hash_key(title, link)
			if key in seen:
				continue
			seen.add(key)

			items.append(
				NewsItem(
					Source=name,
					Title=title,
					Link=link,
					Published=published,
					Summary=summary,
				)
			)
			count_added += 1
			if max_items_per_source is not None and count_added >= max_items_per_source:
				break

	items.sort(key=lambda x: x.Published, reverse=True)
	return items


def render_markdown(
	items: List[NewsItem],
	report_date: Optional[datetime] = None,
	translate_to_zh: bool = True,
) -> str:
	if report_date is None:
		report_date = datetime.now(timezone.utc)
	date_str = report_date.astimezone(pytz.timezone("Asia/Shanghai")).strftime("%Y-%m-%d")
	lines: List[str] = []
	lines.append(f"# AI 新闻日报 {date_str}")
	lines.append("")

	for item in items:
		local_time = item.Published.astimezone(pytz.timezone("Asia/Shanghai")).strftime("%Y-%m-%d %H:%M")
		title = item.Title
		summary = item.Summary
		if translate_to_zh:
			try:
				title = translate_zh(title)
				summary = translate_zh(summary) if summary else summary
			except Exception:
				pass

		lines.append(f"- [{title}]({item.Link})  ")
		lines.append(f"  来源：{item.Source} ｜ 时间：{local_time}")
		if summary:
			snippet = summary
			snippet = snippet.replace("\n", " ")
			snippet = snippet.replace("<p>", "").replace("</p>", "")
			snippet = snippet.replace("<br>", " ").replace("<br/>", " ").replace("<br />", " ")
			lines.append(f"  摘要：{snippet[:300]}...")
		lines.append("")
	return "\n".join(lines)
