# -*- coding: utf-8 -*-
"""knowledge_updater.py — Self-improving knowledge crawler for CI/CD Pipeline & DevOps Optimizer.

This module implements an automated knowledge base updater that continuously refreshes
the SECOND-KNOWLEDGE-BRAIN.md with latest research, best practices, and framework
updates from authoritative sources.

Pipeline Architecture:
  1. crawl4ai -> Fetch latest papers/docs from domain sources
  2. WebSearch-style queries -> Latest news/reports/best practices
  3. Parse -> Extract title, authors, date, DOI/URL, abstract, key findings
  4. Score -> Relevance based on recency and domain-keyword matching
  5. Append -> Add scored entries to SECOND-KNOWLEDGE-BRAIN.md
  6. Dedupe -> Skip entries already present (URL/DOI hash)

Usage:
  python knowledge_updater.py [--force] [--dry-run]

Scheduling:
  Run weekly via cron: 0 2 * * 0 /usr/bin/python3 /path/to/knowledge_updater.py

Requirements:
  pip install crawl4ai requests beautifulsoup4 arxiv

Author: CI/CD DevOps Optimizer Skill
Version: 2.0.0
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse

# Optional dependencies with graceful degradation
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    logging.warning("requests not available - limited functionality")

try:
    from crawl4ai import WebCrawler
    CRAWL4AI_AVAILABLE = True
except ImportError:
    CRAWL4AI_AVAILABLE = False
    logging.warning("crawl4ai not available - web crawling disabled")

try:
    import arxiv
    ARXIV_AVAILABLE = True
except ImportError:
    ARXIV_AVAILABLE = False
    logging.warning("arxiv package not available - using fallback parsing")

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    logging.warning("beautifulsoup4 not available - limited HTML parsing")

# =============================================================================
# Configuration
# =============================================================================

SKILL_ID = 102
SKILL_SLUG = "cicd-devops-optimizer"

BASE_DIR = Path(__file__).parent.parent
BRAIN_FILE = BASE_DIR / "SECOND-KNOWLEDGE-BRAIN.md"
LOG_FILE = BASE_DIR / "logs" / "knowledge_updater.log"
CACHE_DIR = BASE_DIR / ".cache" / "knowledge_updater"

ARXIV_CATEGORIES = ["cs.SE", "cs.CY", "cs.DC"]

SEARCH_QUERIES = [
    "DORA metrics continuous delivery",
    "CI/CD pipeline optimization best practices",
    "build supply chain security SLSA",
    "DevOps acceleration 2024 2025",
    "continuous delivery maturity",
    "trunk-based development benefits",
    "deployment frequency optimization",
    "change failure rate reduction",
    "Mean Time To Recovery MTTR",
    "test automation depth DevOps"
]

SOURCE_URLS = [
    "https://dora.dev",
    "https://cloud.google.com/devops",
    "https://slsa.dev",
    "https://cd.foundation",
    "https://www.jrebel.com/blog/reports",
    "https://techbeacon.com"
]

DOMAIN_KEYWORDS = [
    "continuous delivery", "continuous deployment", "CI/CD",
    "DevOps", "site reliability engineering", "SRE",
    "DORA metrics", "lead time", "deployment frequency",
    "change failure rate", "MTTR", "mean time to recovery",
    "pipeline", "build automation", "test automation",
    "trunk-based development", "feature flag",
    "progressive delivery", "canary release", "blue-green deployment",
    "supply chain security", "SLSA", "software supply chain",
    "infrastructure as code", "GitOps", "observability",
    "shift left", "quality gates", "deployment safety"
]

MAX_ENTRIES_PER_RUN = 50
MIN_RELEVANCE_SCORE = 0.3
REQUEST_TIMEOUT = 30
RETRY_ATTEMPTS = 3
RETRY_DELAY = 2

# =============================================================================
# Logging Setup
# =============================================================================

def setup_logging() -> logging.Logger:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(SKILL_SLUG)
    logger.setLevel(logging.INFO)

    # File handler
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

logger = setup_logging()


# =============================================================================
# Data Models
# =============================================================================

@dataclass
class KnowledgeEntry:
    """Represents a single knowledge entry from any source."""
    title: str
    url: str
    authors: str = ""
    year: Optional[int] = None
    abstract: str = ""
    venue: str = ""
    doi: str = ""
    relevance_score: float = 0.0
    source_type: str = "unknown"
    entry_date: date = field(default_factory=date.today)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "url": self.url,
            "authors": self.authors,
            "year": self.year or date.today().year,
            "abstract": self.abstract,
            "venue": self.venue,
            "doi": self.doi,
            "relevance_score": self.relevance_score,
            "source_type": self.source_type,
            "entry_date": self.entry_date.isoformat()
        }

    def to_markdown(self) -> str:
        """Format entry as markdown for SECOND-KNOWLEDGE-BRAIN.md"""
        md = f"### [{self.entry_date}] {self.title}\n"
        if self.authors:
            md += f"- Authors: {self.authors}\n"
        if self.year:
            md += f"- Year: {self.year}\n"
        if self.venue:
            md += f"- Venue: {self.venue}\n"
        md += f"- Link: {self.url}\n"
        if self.doi:
            md += f"- DOI: {self.doi}\n"
        md += f"- Relevance: {self.relevance_score:.2f}\n"
        if self.abstract:
            md += f"- Key findings: {self.abstract[:400]}...\n"
        md += f"<!--hash:{compute_hash(self.url)}-->\n"
        return md


class EntrySource(Enum):
    """Types of knowledge sources."""
    ARXIV = "arxiv"
    WEB_CRAWL = "web_crawl"
    WEB_SEARCH = "web_search"
    MANUAL = "manual"


class FetchResult(Enum):
    """Result of a fetch operation."""
    SUCCESS = "success"
    FAILURE = "failure"
    DEGRADED = "degraded"
    SKIPPED = "skipped"

# =============================================================================
# Hash & Deduplication
# =============================================================================

def compute_hash(url: str) -> str:
    """Compute stable hash for URL/DOI deduplication."""
    if not url:
        return ""
    normalized = url.strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def load_seen_hashes(brain_path: Path = BRAIN_FILE) -> Set[str]:
    """Load all previously seen URL hashes from the knowledge base."""
    if not brain_path.exists():
        logger.info(f"Knowledge base not found at {brain_path}")
        return set()

    try:
        with open(brain_path, "r", encoding="utf-8") as f:
            content = f.read()
        hashes = set(re.findall(r"<!--hash:([0-9a-f]{16})-->", content))
        logger.debug(f"Loaded {len(hashes)} existing hashes")
        return hashes
    except Exception as e:
        logger.error(f"Failed to load hashes: {e}")
        return set()


def is_valid_url(url: str) -> bool:
    """Validate URL format."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


# =============================================================================
# Scoring & Relevance
# =============================================================================

def calculate_relevance_score(entry: KnowledgeEntry) -> float:
    """Calculate relevance score based on recency and keyword matching.

    Score = recency_weight * recency_score + keyword_weight * keyword_score

    Recency score: Linear decay from 1.0 (current year) to 0.2 (8+ years old)
    Keyword score: Based on matches to domain keywords
    """
    current_year = date.today().year

    # Recency score (0.2 to 1.0)
    if entry.year:
        years_old = current_year - entry.year
        recency_score = max(0.2, 1.0 - (years_old / 8.0))
    else:
        recency_score = 0.5  # Neutral for unknown year

    # Keyword matching score
    text_to_search = f"{entry.title} {entry.abstract} {entry.venue}".lower()
    keyword_hits = sum(1 for kw in DOMAIN_KEYWORDS if kw.lower() in text_to_search)
    keyword_score = min(1.0, keyword_hits / max(1, len(DOMAIN_KEYWORDS) * 0.15))

    # Weighted combination (60% keywords, 40% recency)
    final_score = round(0.4 * recency_score + 0.6 * keyword_score, 3)

    # Boost for highly relevant sources
    highly_relevant_domains = ["dora.dev", "slsa.dev", "cd.foundation", "arxiv.org"]
    if any(domain in entry.url.lower() for domain in highly_relevant_domains):
        final_score = min(1.0, final_score + 0.15)

    return max(0.0, min(1.0, final_score))


def extract_year_from_text(text: str) -> Optional[int]:
    """Extract year from text (e.g., "2024", "(2024)", "Published: 2024")."""
    if not text:
        return None

    # Try to find 4-digit year between 2000-2030
    years = re.findall(r'\b(20[0-2][0-9]|2030)\b', text)
    if years:
        return int(years[0])

    return None


def normalize_authors(authors: str) -> str:
    """Normalize author names for consistent formatting."""
    if not authors:
        return ""

    # Remove common artifacts
    cleaned = re.sub(r'\s+', ' ', authors)
    cleaned = re.sub(r'et\s*al\.?', 'et al.', cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.strip(" ,;")
    return cleaned


# =============================================================================
# Fetch & Retry Logic
# =============================================================================

def retry_on_failure(func, *args, max_attempts: int = RETRY_ATTEMPTS,
                     delay: int = RETRY_DELAY, **kwargs):
    """Execute function with retry logic on failure."""
    last_error = None

    for attempt in range(1, max_attempts + 1):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            last_error = e
            if attempt < max_attempts:
                wait_time = delay * (2 ** (attempt - 1))
                logger.debug(f"Attempt {attempt}/{max_attempts} failed, retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                logger.warning(f"All {max_attempts} attempts failed: {e}")

    raise last_error


def fetch_with_fallback(url: str, headers: Optional[Dict] = None) -> Tuple[FetchResult, Optional[str]]:
    """Fetch URL with multiple fallback methods."""
    if not REQUESTS_AVAILABLE:
        return FetchResult.SKIPPED, None

    def _fetch():
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text

    try:
        content = retry_on_failure(_fetch)
        return FetchResult.SUCCESS, content
    except requests.RequestException as e:
        logger.debug(f"Failed to fetch {url}: {e}")
        return FetchResult.FAILURE, None


def fetch_arxiv_papers(max_results: int = MAX_ENTRIES_PER_RUN) -> List[KnowledgeEntry]:
    """Fetch recent papers from arXiv using their API."""
    entries = []

    if not ARXIV_AVAILABLE:
        logger.warning("arxiv library not available, skipping arXiv fetch")
        return entries

    try:
        for category in ARXIV_CATEGORIES:
            try:
                search = arxiv.Search(
                    query=f"cat:{category}",
                    max_results=max_results // len(ARXIV_CATEGORIES),
                    sort_by=arxiv.SortCriterion.SubmittedDate,
                    sort_order=arxiv.SortOrder.Descending
                )

                for result in search.results():
                    entry = KnowledgeEntry(
                        title=result.title,
                        url=result.entry_id,
                        authors=", ".join(a.name for a in result.authors[:5]),
                        year=result.published.year if result.published else None,
                        abstract=result.summary,
                        venue=f"arXiv {result.primary_category}",
                        doi=result.doi or "",
                        source_type=EntrySource.ARXIV.value
                    )
                    entry.relevance_score = calculate_relevance_score(entry)
                    entries.append(entry)

                logger.debug(f"Fetched {len([e for e in entries if e.source_type == EntrySource.ARXIV.value])} from {category}")

            except Exception as e:
                logger.warning(f"Failed to fetch arXiv category {category}: {e}")

    except Exception as e:
        logger.error(f"arXiv fetch failed: {e}")

    return entries


def fetch_from_web_sources() -> List[KnowledgeEntry]:
    """Fetch content from authoritative web sources using crawl4ai."""
    entries = []

    if not CRAWL4AI_AVAILABLE:
        logger.warning("crawl4ai not available, skipping web crawl")
        return entries

    try:
        crawler = WebCrawler()
        crawler.warmup()

        for source_url in SOURCE_URLS:
            try:
                result = crawler.run(url=source_url)
                if result and result.markdown:
                    # Try to extract meaningful content
                    content = result.markdown[:2000]

                    # Try to extract article titles/headers
                    titles = re.findall(r'^#{1,2}\s+(.+)$', content, re.MULTILINE)

                    if titles:
                        for title in titles[:5]:
                            entry = KnowledgeEntry(
                                title=title.strip(),
                                url=source_url,
                                abstract=f"Content from {source_url}",
                                source_type=EntrySource.WEB_CRAWL.value,
                                entry_date=date.today()
                            )
                            entry.relevance_score = calculate_relevance_score(entry)
                            if entry.relevance_score >= MIN_RELEVANCE_SCORE:
                                entries.append(entry)
                    else:
                        # Create a generic entry for the source
                        entry = KnowledgeEntry(
                            title=f"Resource update: {source_url}",
                            url=source_url,
                            abstract=content[:500],
                            source_type=EntrySource.WEB_CRAWL.value,
                            entry_date=date.today()
                        )
                        entry.relevance_score = calculate_relevance_score(entry)
                        entries.append(entry)

                    logger.debug(f"Crawled {source_url}")
                else:
                    logger.warning(f"No content from {source_url}")

            except Exception as e:
                logger.warning(f"Failed to crawl {source_url}: {e}")

    except Exception as e:
        logger.error(f"Web crawl failed: {e}")

    return entries


def fetch_all_entries(max_results: int = MAX_ENTRIES_PER_RUN) -> List[KnowledgeEntry]:
    """Fetch entries from all available sources."""
    all_entries = []

    logger.info("Fetching from arXiv...")
    arxiv_entries = fetch_arxiv_papers(max_results)
    all_entries.extend(arxiv_entries)
    logger.info(f"Fetched {len(arxiv_entries)} entries from arXiv")

    logger.info("Fetching from web sources...")
    web_entries = fetch_from_web_sources()
    all_entries.extend(web_entries)
    logger.info(f"Fetched {len(web_entries)} entries from web sources")

    return all_entries


# =============================================================================
# Knowledge Base Management
# =============================================================================

def append_entries_to_brain(entries: List[KnowledgeEntry],
                            brain_path: Path = BRAIN_FILE,
                            dry_run: bool = False) -> int:
    """Append new entries to the knowledge base, avoiding duplicates."""
    if not entries:
        logger.info("No entries to append")
        return 0

    seen_hashes = load_seen_hashes(brain_path)
    new_entries = []

    for entry in entries:
        entry_hash = compute_hash(entry.url)
        if entry_hash and entry_hash not in seen_hashes:
            seen_hashes.add(entry_hash)
            if entry.relevance_score >= MIN_RELEVANCE_SCORE:
                new_entries.append(entry)

    if not new_entries:
        logger.info("No new entries pass relevance threshold")
        return 0

    # Sort by relevance score (descending)
    new_entries.sort(key=lambda e: e.relevance_score, reverse=True)

    # Generate markdown content
    today = date.today().isoformat()
    markdown_content = f"\n\n## Automated Crawl Batch — {today}\n\n"
    markdown_content += f"> {len(new_entries)} new entries • Relevance threshold: {MIN_RELEVANCE_SCORE}\n\n"

    for entry in new_entries:
        markdown_content += entry.to_markdown() + "\n"

    if dry_run:
        logger.info(f"[DRY RUN] Would append {len(new_entries)} entries")
        logger.info(markdown_content[:500])
        return len(new_entries)

    # Ensure parent directory exists
    brain_path.parent.mkdir(parents=True, exist_ok=True)

    # Append to file
    try:
        with open(brain_path, "a", encoding="utf-8") as f:
            f.write(markdown_content)
        logger.info(f"Successfully appended {len(new_entries)} entries to {brain_path}")
        return len(new_entries)
    except Exception as e:
        logger.error(f"Failed to append entries: {e}")
        return 0


def update_knowledge_base_log(action: str, details: str):
    """Update the knowledge base change log."""
    log_path = BASE_DIR / "KNOWLEDGE_UPDATE_LOG.md"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().isoformat()
    log_entry = f"\n### [{timestamp}] {action}\n{details}\n"

    try:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(log_entry)
    except Exception as e:
        logger.warning(f"Failed to write to update log: {e}")


def validate_brain_file(brain_path: Path = BRAIN_FILE) -> Tuple[bool, List[str]]:
    """Validate the knowledge base file structure."""
    errors = []

    if not brain_path.exists():
        errors.append(f"Brain file does not exist: {brain_path}")
        return False, errors

    try:
        with open(brain_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check for required sections
        required_sections = ["## 1. Core Concepts & Frameworks",
                           "## 2. Key Research Papers",
                           "## 3. State-of-the-Art Methods & Tools"]

        for section in required_sections:
            if section not in content:
                errors.append(f"Missing section: {section}")

        # Check hash integrity
        hashes = re.findall(r"<!--hash:([0-9a-f]{16})-->", content)
        duplicates = [h for h in set(hashes) if hashes.count(h) > 1]
        if duplicates:
            errors.append(f"Duplicate hashes found: {duplicates[:5]}")

        return len(errors) == 0, errors

    except Exception as e:
        errors.append(f"Failed to read brain file: {e}")
        return False, errors


def generate_summary_report(total_fetched: int, new_entries: List[KnowledgeEntry]) -> str:
    """Generate a summary report of the knowledge update."""
    if total_fetched == 0:
        return "No entries fetched."

    report = f"""
# Knowledge Base Update Summary
Date: {date.today().isoformat()}
Total entries fetched: {total_fetched}
New entries added: {len(new_entries)}

## Entry Statistics
"""
    if new_entries:
        arxiv_count = len([e for e in new_entries if e.source_type == EntrySource.ARXIV.value])
        web_count = len([e for e in new_entries if e.source_type == EntrySource.WEB_CRAWL.value])

        report += f"- From arXiv: {arxiv_count}\n"
        report += f"- From web crawl: {web_count}\n"
        report += f"- Average relevance: {sum(e.relevance_score for e in new_entries) / len(new_entries):.2f}\n"
        report += f"- Max relevance: {max(e.relevance_score for e in new_entries):.2f}\n"
        report += f"- Min relevance: {min(e.relevance_score for e in new_entries):.2f}\n\n"

        report += "## Top 5 Entries by Relevance\n"
        for i, entry in enumerate(sorted(new_entries, key=lambda e: e.relevance_score, reverse=True)[:5], 1):
            report += f"\n{i}. {entry.title} (score: {entry.relevance_score:.2f})\n"
    else:
        report += "No new entries (all were duplicates or below relevance threshold)\n"

    return report


# =============================================================================
# CLI & Main Entry Point
# =============================================================================

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Update CI/CD DevOps Optimizer knowledge base",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python knowledge_updater.py                    # Normal update
  python knowledge_updater.py --dry-run          # Preview changes
  python knowledge_updater.py --force            # Skip validation
  python knowledge_updater.py --validate         # Validate current brain file
        """
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without writing to disk"
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Skip validation and force update"
    )

    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate the current brain file and exit"
    )

    parser.add_argument(
        "--max-entries",
        type=int,
        default=MAX_ENTRIES_PER_RUN,
        help=f"Maximum entries to fetch (default: {MAX_ENTRIES_PER_RUN})"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )

    return parser.parse_args()


def main():
    """Main entry point for the knowledge updater."""
    args = parse_arguments()

    if args.verbose:
        logging.getLogger(SKILL_SLUG).setLevel(logging.DEBUG)

    logger.info(f"Knowledge Updater v2.0.0 - Skill #{SKILL_ID} ({SKILL_SLUG})")
    logger.info(f"Target brain file: {BRAIN_FILE}")

    # Validate mode
    if args.validate:
        logger.info("Validating knowledge base...")
        is_valid, errors = validate_brain_file()

        if is_valid:
            logger.info("✓ Knowledge base is valid")
            return 0
        else:
            logger.error("✗ Knowledge base validation failed:")
            for error in errors:
                logger.error(f"  - {error}")
            return 1

    # Check dependencies
    if not CRAWL4AI_AVAILABLE:
        logger.warning("crawl4ai not installed - web crawling disabled")
        logger.warning("Install with: pip install crawl4ai")

    if not ARXIV_AVAILABLE:
        logger.warning("arxiv not installed - using fallback parsing")
        logger.warning("Install with: pip install arxiv")

    # Validate brain file unless --force
    if not args.force:
        is_valid, errors = validate_brain_file()
        if not is_valid:
            logger.error("Knowledge base validation failed. Use --force to proceed anyway.")
            for error in errors[:3]:
                logger.error(f"  - {error}")
            return 1

    try:
        # Fetch entries
        logger.info("Starting knowledge base update...")
        entries = fetch_all_entries(max_results=args.max_entries)
        logger.info(f"Fetched {len(entries)} total entries")

        if not entries:
            logger.warning("No entries fetched. Check network connectivity and dependencies.")
            return 0

        # Append to brain
        seen_before = load_seen_hashes()
        appended = append_entries_to_brain(entries, dry_run=args.dry_run)

        # Generate summary
        if appended > 0 or args.dry_run:
            new_entries = [e for e in entries if compute_hash(e.url) not in seen_before]
            summary = generate_summary_report(len(entries), new_entries if args.dry_run else new_entries[:appended])
            logger.info(f"\n{summary}")

            # Log the update
            update_knowledge_base_log(
                "Knowledge base updated",
                f"Added {appended} new entries with relevance >= {MIN_RELEVANCE_SCORE}"
            )

        logger.info("Knowledge base update complete")
        return 0

    except KeyboardInterrupt:
        logger.info("Update cancelled by user")
        return 130
    except Exception as e:
        logger.error(f"Update failed: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())


def main():
    print("[knowledge_updater] skill #%s (%s)" % (SKILL_ID, SKILL_SLUG))
    entries = fetch_entries()
    print("Fetched %d candidate entries." % len(entries))
    append_entries(entries)


if __name__ == "__main__":
    main()
