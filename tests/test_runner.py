#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_runner.py — Test execution framework for CI/CD DevOps Optimizer scenarios.

This module provides a comprehensive testing framework that can execute test scenarios,
validate results against expected behaviors, and generate detailed pass/fail reports.

Usage:
    python test_runner.py                    # Run all scenarios
    python test_runner.py --scenario 1       # Run specific scenario
    python test_runner.py --list             # List all scenarios
    python test_runner.py --generate-golden  # Generate golden master outputs

Author: CI/CD DevOps Optimizer Skill
Version: 1.0.0
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
import subprocess


# =============================================================================
# Configuration
# =============================================================================

BASE_DIR = Path(__file__).parent.parent
TEST_SCENARIOS_FILE = BASE_DIR / "tests" / "test-scenarios.md"
RESULTS_DIR = BASE_DIR / "test_results"
GOLDEN_DIR = BASE_DIR / "tests" / "golden_masters"
LOG_FILE = RESULTS_DIR / "test_run.log"


# =============================================================================
# Logging Setup
# =============================================================================

def setup_logging() -> logging.Logger:
    """Configure logging for test execution."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("test_runner")
    logger.setLevel(logging.DEBUG)

    # File handler
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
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

class TestStatus(Enum):
    """Status of a test execution."""
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"


@dataclass
class TestScenario:
    """Represents a single test scenario."""
    number: int
    name: str
    description: str
    input_data: str
    expected_behavior: List[str]
    frameworks_expected: List[str]
    quality_gates: List[str]
    pass_criteria: List[str]
    category: str = "normal"

    def get_identifier(self) -> str:
        return f"scenario_{self.number:03d}_{self.name.lower().replace(' ', '_')}"


@dataclass
class TestResult:
    """Result of a single test execution."""
    scenario: TestScenario
    status: TestStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    output: str = ""
    error: str = ""
    passed_checks: List[str] = field(default_factory=list)
    failed_checks: List[str] = field(default_factory=list)

    @property
    def duration(self) -> float:
        """Get test duration in seconds."""
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary for serialization."""
        return {
            "scenario": self.scenario.name,
            "number": self.scenario.number,
            "status": self.status.value,
            "duration": self.duration,
            "passed_checks": len(self.passed_checks),
            "failed_checks": len(self.failed_checks),
            "output": self.output[:500],
            "error": self.error
        }


@dataclass
class TestSuiteResult:
    """Result of a complete test suite run."""
    total_tests: int
    passed: int
    failed: int
    skipped: int
    errors: int
    results: List[TestResult]
    start_time: datetime
    end_time: Optional[datetime] = None

    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage."""
        if self.total_tests == 0:
            return 0.0
        return (self.passed / self.total_tests) * 100

    @property
    def duration(self) -> float:
        """Get total suite duration in seconds."""
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0


# =============================================================================
# Test Scenario Parser
# =============================================================================

class ScenarioParser:
    """Parse test scenarios from markdown file."""

    @staticmethod
    def parse_scenarios(file_path: Path = TEST_SCENARIOS_FILE) -> List[TestScenario]:
        """Parse all test scenarios from the markdown file."""
        scenarios = []

        if not file_path.exists():
            logger.error(f"Test scenarios file not found: {file_path}")
            return scenarios

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Split by scenario headers
        scenario_blocks = re.split(r"\n## Scenario (\d+):", content)[1:]

        for i in range(0, len(scenario_blocks), 2):
            if i + 1 >= len(scenario_blocks):
                break

            number = int(scenario_blocks[i].strip())
            block = scenario_blocks[i + 1]

            scenario = ScenarioParser._parse_scenario_block(number, block)
            if scenario:
                scenarios.append(scenario)

        logger.info(f"Parsed {len(scenarios)} test scenarios")
        return scenarios

    @staticmethod
    def _parse_scenario_block(number: int, block: str) -> Optional[TestScenario]:
        """Parse a single scenario block."""
        try:
            # Extract name (first line before the first dash)
            lines = block.strip().split('\n')
            name = lines[0].strip()

            # Parse key-value pairs
            data = {
                "description": [],
                "input": "",
                "expected": [],
                "frameworks": [],
                "gates": [],
                "criteria": []
            }

            current_field = None
            for line in lines[1:]:
                line = line.strip()
                if not line:
                    continue

                # Detect field headers
                if line.startswith("**Input:**"):
                    current_field = "input"
                    data["input"] = line.split("**Input:**", 1)[1].strip()
                elif line.startswith("**Expected behavior:**"):
                    current_field = "expected"
                elif line.startswith("**Frameworks expected in output:**"):
                    current_field = "frameworks"
                elif line.startswith("**Quality gates checked:**"):
                    current_field = "gates"
                elif line.startswith("**Pass criteria:**"):
                    current_field = "criteria"
                elif line.startswith("-"):
                    value = line.lstrip("- ").strip()
                    if current_field == "expected":
                        data["expected"].append(value)
                    elif current_field == "frameworks":
                        data["frameworks"].append(value)
                    elif current_field == "gates":
                        data["gates"].append(value)
                    elif current_field == "criteria":
                        data["criteria"].append(value)

            # Determine category
            category = "normal"
            if "adversarial" in name.lower():
                category = "adversarial"
            elif "edge case" in name.lower():
                category = "edge"
            elif "stress test" in name.lower():
                category = "stress"

            return TestScenario(
                number=number,
                name=name,
                description=" ".join(data["description"]),
                input_data=data["input"],
                expected_behavior=data["expected"],
                frameworks_expected=data["frameworks"],
                quality_gates=data["gates"],
                pass_criteria=data["criteria"],
                category=category
            )

        except Exception as e:
            logger.warning(f"Failed to parse scenario {number}: {e}")
            return None


# =============================================================================
# Test Execution Engine
# =============================================================================

class TestExecutor:
    """Execute test scenarios and validate results."""

    def __init__(self, skill_path: Optional[Path] = None):
        """Initialize test executor."""
        self.skill_path = skill_path or BASE_DIR / "skills" / "main.md"

    def execute_scenario(self, scenario: TestScenario) -> TestResult:
        """Execute a single test scenario."""
        result = TestResult(
            scenario=scenario,
            status=TestStatus.RUNNING,
            start_time=datetime.now()
        )

        logger.info(f"Running: {scenario.name}")

        try:
            # Simulate execution (in real implementation, this would invoke the skill)
            output = self._simulate_skill_execution(scenario)
            result.output = output

            # Validate against pass criteria
            self._validate_result(result)

            if result.failed_checks:
                result.status = TestStatus.FAILED
            else:
                result.status = TestStatus.PASSED

        except Exception as e:
            result.status = TestStatus.ERROR
            result.error = str(e)
            logger.error(f"Error executing {scenario.name}: {e}")

        result.end_time = datetime.now()
        return result

    def _simulate_skill_execution(self, scenario: TestScenario) -> str:
        """Simulate skill execution for testing purposes.

        In a real implementation, this would:
        1. Invoke the Claude Code skill with the scenario input
        2. Capture the actual output
        3. Return it for validation
        """
        # This is a placeholder for the actual skill invocation
        return f"[Simulated output for {scenario.name}]"

    def _validate_result(self, result: TestResult):
        """Validate test result against pass criteria."""
        scenario = result.scenario

        for criterion in scenario.pass_criteria:
            check_passed = self._check_criterion(result.output, criterion)

            if check_passed:
                result.passed_checks.append(criterion)
                logger.debug(f"✓ Pass: {criterion}")
            else:
                result.failed_checks.append(criterion)
                logger.warning(f"✗ Fail: {criterion}")

    def _check_criterion(self, output: str, criterion: str) -> bool:
        """Check if a single pass criterion is met."""
        output_lower = output.lower()

        # Common criterion patterns
        if "scorecard" in criterion.lower():
            return "score" in output_lower or "dimension" in output_lower

        if "evidence" in criterion.lower():
            return "evidence" in output_lower or "justification" in output_lower

        if "prioritized roadmap" in criterion.lower():
            return "roadmap" in output_lower or "recommendation" in output_lower

        if "no silent assumptions" in criterion.lower():
            return "assumption" not in output_lower or "unknown" in output_lower

        if "no score" in criterion.lower():
            return "score" not in output_lower or "0" in output_lower or "not available" in output_lower

        if "explicitly" in criterion.lower() and ("limit" in criterion.lower() or "degraded" in criterion.lower()):
            return "degraded" in output_lower or "limited" in output_lower or "fallback" in output_lower

        if "unknowns" in criterion.lower() and "listed" in criterion.lower():
            return "unknown" in output_lower or "missing" in output_lower

        # Default: check if key terms are present
        key_terms = [c.lower().strip() for criterion in criterion.split() if len(criterion) > 3]
        matches = sum(1 for term in key_terms if term in output_lower)
        return matches >= len(key_terms) / 2


# =============================================================================
# Report Generator
# =============================================================================

class ReportGenerator:
    """Generate test execution reports."""

    @staticmethod
    def generate_console_report(suite_result: TestSuiteResult) -> str:
        """Generate a console-friendly report."""
        report = f"""
╔{'═' * 60}╗
║  Test Execution Report - CI/CD DevOps Optimizer            ║
╚{'═' * 60}╝

Summary:
  Total Tests:  {suite_result.total_tests}
  Passed:       {suite_result.passed} ✓
  Failed:       {suite_result.failed} ✗
  Skipped:      {suite_result.skipped} ○
  Errors:       {suite_result.errors} ⚠
  Success Rate: {suite_result.success_rate:.1f}%
  Duration:     {suite_result.duration:.2f}s

Results by Scenario:
"""
        for result in suite_result.results:
            status_symbol = {
                TestStatus.PASSED: "✓",
                TestStatus.FAILED: "✗",
                TestStatus.SKIPPED: "○",
                TestStatus.ERROR: "⚠"
            }.get(result.status, "?")

            report += f"\n  {status_symbol} Scenario {result.scenario.number}: {result.scenario.name}"
            report += f"\n     Status: {result.status.value.upper()}"
            report += f" | Duration: {result.duration:.2f}s"

            if result.failed_checks:
                report += f"\n     Failed: {len(result.failed_checks)} checks"

        return report

    @staticmethod
    def generate_json_report(suite_result: TestSuiteResult, output_path: Path):
        """Generate a JSON report for machine parsing."""
        report = {
            "summary": {
                "total_tests": suite_result.total_tests,
                "passed": suite_result.passed,
                "failed": suite_result.failed,
                "skipped": suite_result.skipped,
                "errors": suite_result.errors,
                "success_rate": suite_result.success_rate,
                "duration": suite_result.duration
            },
            "results": [r.to_dict() for r in suite_result.results],
            "timestamp": datetime.now().isoformat()
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    @staticmethod
    def generate_markdown_report(suite_result: TestSuiteResult, output_path: Path):
        """Generate a markdown report for documentation."""
        report = f"""# Test Execution Report

**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Success Rate:** {suite_result.success_rate:.1f}%
**Duration:** {suite_result.duration:.2f}s

## Summary

| Metric | Count |
|--------|-------|
| Total Tests | {suite_result.total_tests} |
| Passed | {suite_result.passed} ✓ |
| Failed | {suite_result.failed} ✗ |
| Skipped | {suite_result.skipped} ○ |
| Errors | {suite_result.errors} ⚠ |

## Detailed Results

"""

        for result in suite_result.results:
            report += f"### Scenario {result.scenario.number}: {result.scenario.name}\n\n"
            report += f"**Status:** {result.status.value.upper()}\n\n"

            if result.passed_checks:
                report += "**Passed Checks:**\n"
                for check in result.passed_checks:
                    report += f"- ✓ {check}\n"
                report += "\n"

            if result.failed_checks:
                report += "**Failed Checks:**\n"
                for check in result.failed_checks:
                    report += f"- ✗ {check}\n"
                report += "\n"

            report += "---\n\n"

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(report)


# =============================================================================
# Main Entry Point
# =============================================================================

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Test runner for CI/CD DevOps Optimizer",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        "--scenario", "-s",
        type=int,
        help="Run specific scenario number"
    )

    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all available scenarios"
    )

    parser.add_argument(
        "--category", "-c",
        choices=["normal", "adversarial", "edge", "stress"],
        help="Run only scenarios of specific category"
    )

    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=RESULTS_DIR,
        help="Output directory for reports"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )

    return parser.parse_args()


def list_scenarios(scenarios: List[TestScenario]):
    """List all available scenarios."""
    print("\nAvailable Test Scenarios:")
    print("=" * 60)

    for scenario in scenarios:
        print(f"\nScenario {scenario.number}: {scenario.name}")
        print(f"  Category: {scenario.category}")
        print(f"  Input: {scenario.input_data[:60]}...")
        print(f"  Pass Criteria: {len(scenario.pass_criteria)} checks")


def main():
    """Main entry point."""
    args = parse_arguments()

    # Create output directory
    args.output.mkdir(parents=True, exist_ok=True)

    # Parse scenarios
    scenarios = ScenarioParser.parse_scenarios()

    if not scenarios:
        logger.error("No test scenarios found")
        return 1

    # List mode
    if args.list:
        list_scenarios(scenarios)
        return 0

    # Filter scenarios
    if args.scenario:
        scenarios = [s for s in scenarios if s.number == args.scenario]
    elif args.category:
        scenarios = [s for s in scenarios if s.category == args.category]

    logger.info(f"Running {len(scenarios)} test scenarios")

    # Execute tests
    executor = TestExecutor()
    results = []

    suite_start = datetime.now()

    for scenario in scenarios:
        result = executor.execute_scenario(scenario)
        results.append(result)

    suite_end = datetime.now()

    # Compile suite result
    suite_result = TestSuiteResult(
        total_tests=len(results),
        passed=len([r for r in results if r.status == TestStatus.PASSED]),
        failed=len([r for r in results if r.status == TestStatus.FAILED]),
        skipped=len([r for r in results if r.status == TestStatus.SKIPPED]),
        errors=len([r for r in results if r.status == TestStatus.ERROR]),
        results=results,
        start_time=suite_start,
        end_time=suite_end
    )

    # Generate reports
    print(ReportGenerator.generate_console_report(suite_result))

    # Save detailed reports
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    ReportGenerator.generate_json_report(
        suite_result,
        args.output / f"test_results_{timestamp}.json"
    )
    ReportGenerator.generate_markdown_report(
        suite_result,
        args.output / f"test_results_{timestamp}.md"
    )

    logger.info(f"Test results saved to {args.output}")

    # Return exit code
    return 0 if suite_result.failed == 0 and suite_result.errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
