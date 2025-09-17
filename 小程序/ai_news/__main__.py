import argparse
import os
from datetime import datetime, timezone
from typing import List, Dict

import yaml

from .fetch import fetch_sources, render_markdown


def load_sources_from_yaml(path: str) -> List[Dict[str, str]]:
	with open(path, "r", encoding="utf-8") as f:
		return yaml.safe_load(f) or []


def main() -> None:
	parser = argparse.ArgumentParser(description="AI 资讯收集器：抓取RSS并生成Markdown日报")
	parser.add_argument("--days", type=int, default=1, help="抓取近多少天内的内容，默认1天")
	parser.add_argument("--max-per-source", type=int, default=None, help="每个源的最大条目数(可选)")
	parser.add_argument("--sources", type=str, default=os.path.join(os.path.dirname(__file__), "sources.yaml"), help="RSS源配置文件路径")
	parser.add_argument("--output-dir", type=str, default=os.path.join(os.getcwd(), "outputs"), help="Markdown输出目录")
	parser.add_argument("--no-translate", action="store_true", help="不进行中文翻译（默认翻译为中文）")
	args = parser.parse_args()

	sources = load_sources_from_yaml(args.sources)
	items = fetch_sources(sources, days=args.days, max_items_per_source=args.max_per_source)

	os.makedirs(args.output_dir, exist_ok=True)
	date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
	out_path = os.path.join(args.output_dir, f"ai-news-{date_str}.md")

	markdown = render_markdown(items, translate_to_zh=(not args.no_translate))
	with open(out_path, "w", encoding="utf-8-sig") as f:
		f.write(markdown)

	print(f"已生成: {out_path}")


if __name__ == "__main__":
	main()
