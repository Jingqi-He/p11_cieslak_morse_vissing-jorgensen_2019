"""Build the shared FOMC calendar, Figure 1 and the Part C exhibits."""

import locale
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from atomic_io import atomic_write_bytes, published_files
from pull_fomc_sources import fed_sources
from prepare_table2 import author_input_path
from pull_table2_wrds import ftse_cache_path
from pull_fed_funds_target import TARGET_NAME, clean_file_names, raw_file_names
from build_part_d import output_names as part_d_output_names
from settings import config

DATA = config("DATA_DIR")
OUTPUT = config("OUTPUT_DIR")
CLEAN = DATA / "clean"
MANUAL = config("MANUAL_DATA_DIR")
PYTHON = sys.executable
DAILY_FACTORS = DATA / "raw/F-F_Research_Data_Factors_daily.csv"
DOIT_CONFIG = {
    "backend": "sqlite3",
    "dep_file": str(ROOT / ".doit-db.sqlite"),
    "default_tasks": ["project"],
}
SOURCE_FILES = [DATA / "raw" / name for name in fed_sources()]
CALENDAR_FILES = [
    CLEAN / f"{name}.{ext}"
    for name in ("fomc_meetings", "fomc_calendar_daily")
    for ext in ("csv", "parquet")
]
VALIDATION_FILES = [
    CLEAN / "author_calendar_reference.parquet",
    CLEAN / "calendar_reconciliation.parquet",
    *[
        OUTPUT / name
        for name in (
            "calendar_validation_by_year.csv",
            "calendar_validation_by_cycle_day.csv",
            "calendar_unmatched_dates.csv",
            "calendar_label_mismatches.csv",
            "calendar_excluded_dates.csv",
            "calendar_validation_summary.json",
        )
    ],
]
FIGURE_STEMS = [
    "figure2_fomc_meeting_timing",
    "figure2_fomc_meeting_timing_updated",
    "calendar_validation_by_cycle_day",
]
EXHIBIT_FILES = [
    OUTPUT / f"{stem}.{ext}"
    for stem in FIGURE_STEMS
    for ext in ("png", "pdf", "svg", "html")
]
EXHIBIT_FILES += [
    OUTPUT / name
    for name in (
        "calendar_validation_table.tex",
        "calendar_report_macros.tex",
        "calendar_captions.json",
    )
]


def script_action(script, *args):
    """Use this interpreter, with argument boundaries preserved on every OS."""
    return [PYTHON, str(ROOT / "src" / script), *args]


def task_calendar_sources():
    """Download/cache official Fed sources; raw data stays out of Git."""
    return {
        "actions": [script_action("pull_fomc_sources.py")],
        "file_dep": [
            "dodo.py",
            "src/pull_fomc_sources.py",
            "src/atomic_io.py",
            "src/settings.py",
        ],
        "targets": [*SOURCE_FILES, DATA / "raw/source_manifest.json"],
    }


def task_calendar_clean():
    """Construct the shared calendar independently of the authors' dates."""
    return {
        "actions": [script_action("clean_fomc_calendar.py")],
        "task_dep": ["calendar_sources"],
        "file_dep": [
            "dodo.py",
            "src/atomic_io.py",
            *SOURCE_FILES,
            "src/clean_fomc_calendar.py",
            "src/pull_fomc_sources.py",
            "src/settings.py",
            "src/calendar_contract.py",
        ],
        "targets": CALENDAR_FILES,
        "clean": True,
    }


def task_calendar_validation():
    """Reconcile every original-sample date against the independent reference."""
    return {
        "actions": [script_action("validate_fomc_calendar.py")],
        "task_dep": ["calendar_clean"],
        "file_dep": [
            "dodo.py",
            *CALENDAR_FILES,
            "src/validate_fomc_calendar.py",
            "src/author_reference.py",
            "src/calendar_contract.py",
            "src/settings.py",
            MANUAL / "author_scheduled_meetings.csv",
            MANUAL / "author_reference_provenance.json",
        ],
        "targets": VALIDATION_FILES,
        "clean": True,
    }


def task_calendar_exhibits():
    """Create Figure 2, the update, validation table/figure and report inputs."""
    return {
        "actions": [script_action("plot_fomc_calendar.py")],
        "task_dep": ["calendar_validation"],
        "file_dep": [
            "dodo.py",
            *VALIDATION_FILES,
            *CALENDAR_FILES,
            "src/plot_fomc_calendar.py",
            "src/settings.py",
        ],
        "targets": EXHIBIT_FILES,
        "clean": True,
    }


def task_calendar_notebook():
    """Execute the version-controlled Jupytext walkthrough."""
    return {
        "actions": [script_action("build_calendar_notebook.py")],
        "task_dep": ["calendar_exhibits"],
        "file_dep": [
            "dodo.py",
            *EXHIBIT_FILES,
            *VALIDATION_FILES,
            *CALENDAR_FILES,
            "src/02_fomc_calendar.ipynb.py",
            "src/build_calendar_notebook.py",
            "src/settings.py",
        ],
        "targets": [OUTPUT / "02_fomc_calendar.ipynb"],
        "clean": True,
    }


def compile_report(name="part_a_report"):
    """Compile the selected report using the configured output path."""
    if shutil.which("latexmk") is None:
        raise RuntimeError(
            "Install TeX Live/MacTeX with latexmk, or run doit part_a_data for the data-only build."
        )
    env = os.environ.copy()
    env["LC_ALL"] = "C"
    assets = [ROOT / ".latexmkrc", ROOT / "reports/part_a_report.tex"]
    assets.extend(path for path in EXHIBIT_FILES if path.suffix in (".pdf", ".tex"))
    if name in ("project_report", "part_c_report"):
        assets.extend([
            ROOT / "reports/project_report.tex", OUTPUT / "table2_msci.tex", OUTPUT / "table2_ftse.tex",
            OUTPUT / "table2_source_comparison.tex", OUTPUT / "table2_ftse_later.tex",
        ])
    if name == "part_c_report":
        assets.extend([
            ROOT / "reports/part_c_report.tex", ROOT / "reports/table6_section.tex",
            ROOT / "reports/figure1_section.tex", ROOT / "reports/part_d_section.tex",
            ROOT / "reports/size_extension_section.tex", OUTPUT / "size_extension.tex",
            OUTPUT / "size_extension_summary.tex",
            OUTPUT / "table6_summary.tex",
            *[OUTPUT / f"table6_{version}.tex" for version in ("replication", "date_comparison", "update")],
            *[path for path in figure1_files() if path.suffix == ".pdf"],
            ROOT / "reports/part_d_appendix.tex",
        ])

    # Windows TeX Live can reject a Unicode output directory passed to latexmk.
    with TemporaryDirectory(prefix="fomc-report-") as stage:
        stage = Path(stage)
        with published_files(OUTPUT):
            for asset in assets:
                shutil.copyfile(asset, stage / asset.name)
        if name == "part_c_report":
            with published_files(OUTPUT / "part_d"):
                for asset in part_d_report_files():
                    shutil.copyfile(asset, stage / asset.name)
        result = subprocess.run(
            ["latexmk", "-pdf", "-halt-on-error", "-interaction=nonstopmode", f"{name}.tex"],
            cwd=stage,
            check=False,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        log = OUTPUT / f"{name}_build.log"
        log.write_bytes(result.stdout)
        if result.returncode:
            tail = result.stdout[-3000:].decode(locale.getencoding(), errors="replace")
            raise RuntimeError(f"LaTeX build failed; see {log}\n{tail}")
        pdf = OUTPUT / f"{name}.pdf"
        atomic_write_bytes(pdf, (stage / pdf.name).read_bytes())
    print(f"Compiled {pdf}")


def task_calendar_report():
    """Compile one report containing all Part A exhibits and generated numbers."""
    return {
        "actions": [compile_report],
        "task_dep": ["calendar_exhibits"],
        "file_dep": ["dodo.py", ".latexmkrc", *EXHIBIT_FILES, "reports/part_a_report.tex"],
        "targets": [OUTPUT / "part_a_report.pdf"],
        "clean": True,
    }


def task_build_chartbook_site():
    """Build the project ChartBook with the exhibits from all four parts."""
    return {
        "actions": [script_action("build_calendar_site.py")],
        "task_dep": ["calendar_notebook", "figure1", "table2_source_comparison",
                     "table2_replication_check", "table2_wrds", "table6", "part_d", "size_extension"],
        "file_dep": [
            "dodo.py",
            *EXHIBIT_FILES,
            *VALIDATION_FILES,
            *CALENDAR_FILES,
            *table2_files("msci"),
            *table2_files("ftse"),
            *table2_files("ftse_later"),
            *figure1_files(),
            *table6_files("replication"),
            *table6_files("date_comparison"),
            *table6_files("update"),
            CLEAN / "board_meetings_fed.csv",
            CLEAN / "table6_board_audit.csv",
            OUTPUT / "table2_source_comparison.csv",
            *[OUTPUT / "part_d" / name for name in part_d_output_names()],
            CLEAN / f"{TARGET_NAME}.parquet",
            OUTPUT / "02_fomc_calendar.ipynb",
            OUTPUT / "size_extension.csv", OUTPUT / "size_extension.html",
            "chartbook.toml",
            "README.md",
            "src/atomic_io.py",
            "src/build_calendar_site.py",
            *list((ROOT / "docs_src").rglob("*.md")),
        ],
        "targets": [ROOT / "docs/index.html", ROOT / "docs/index.json"],
        "clean": True,
    }


def pytest_task(report_name, test_paths=(), extra_requirements=()):
    """Build a pytest task with its own report and test file dependencies."""
    report = OUTPUT / report_name
    test_files = test_paths or list((ROOT / "tests").glob("*.py"))
    return {
        "task_dep": ["calendar_validation"],
        "actions": [[PYTHON, "-m", "pytest", "-q", f"--junitxml={report}", *test_paths]],
        "file_dep": [
            "dodo.py",
            *CALENDAR_FILES,
            *VALIDATION_FILES,
            "pytest.ini",
            "requirements-part-a.txt",
            *extra_requirements,
            *list((ROOT / "src").glob("*.py")),
            *test_files,
        ],
        "targets": [report],
        "clean": True,
    }


def task_run_pytest():
    """Run the full project test suite with the Part C dependencies installed."""
    return pytest_task("pytest_results.xml", extra_requirements=("requirements-table2.txt", "requirements-part-c.txt"))


def task_run_part_a_pytest():
    """Run the tests supported by the standalone Part A dependencies."""
    return pytest_task("pytest_part_a_results.xml", test_paths=(
        "src/test_misc_tools.py",
        "tests/test_fomc_calendar.py",
        "tests/test_fomc_returns.py",
        "tests/test_pr_review_regressions.py",
    ))


def task_part_a_data():
    """Build and validate all Part A data/exhibits without requiring LaTeX."""
    return {"actions": [], "task_dep": ["calendar_exhibits", "run_part_a_pytest"]}


def task_part_a():
    """Complete the standalone Part A data, exhibits, notebook and report."""
    return {
        "actions": [],
        "task_dep": [
            "part_a_data",
            "calendar_notebook",
            "calendar_report",
        ],
    }


def figure1_files():
    """Return the data and figures generated by Part B."""
    return [
        OUTPUT / "figure1" / f"figure1_fomc_stock_returns{suffix}.{ext}"
        for suffix in ("", "_updated")
        for ext in ("csv", "png", "pdf")
    ]

def task_fama_french_factors():
    """Download Ken French's daily factors if the file is not already in _data/raw."""
    return {
        "actions": [script_action("pull_fama_french.py")],
        "file_dep": [
            "dodo.py",
            "src/pull_fama_french.py",
            "src/clean_fama_french.py",
            "src/atomic_io.py",
            "src/settings.py",
        ],
        # figure1 and part_d list this file in file_dep, so doit runs this first.
        # No clean action: `doit clean` must not delete a chosen data vintage.
        "targets": [DATA / "raw/F-F_Research_Data_Factors_daily.csv"],
    }


def task_figure1():
    """Build the original and updated U.S. equity return profiles."""
    return {
        "actions": [[*script_action("plot_fomc_returns.py"), "--factors", str(DAILY_FACTORS)]],
        "task_dep": ["calendar_clean"],
        "file_dep": [
            "dodo.py",
            DAILY_FACTORS,
            CLEAN / "fomc_calendar_daily.parquet",
            "src/atomic_io.py",
            "src/clean_fama_french.py",
            "src/plot_fomc_returns.py",
            "src/settings.py",
        ],
        "targets": figure1_files(),
        "clean": True,
    }


PART_D_TARGET_FILES = [DATA / "raw/fred" / name for name in raw_file_names()] + [
    CLEAN / name for name in clean_file_names()
]


def clean_part_d_target():
    """Remove the FRED cache while holding the clean-directory publication lock."""
    from filelock import FileLock

    CLEAN.mkdir(parents=True, exist_ok=True)
    with FileLock(str(CLEAN / ".publish.lock")):
        for path in PART_D_TARGET_FILES:
            path.unlink(missing_ok=True)


def task_part_d_target():
    """Pull the fed funds target (point and range) from FRED for Part D."""
    return {
        "actions": [script_action("pull_fed_funds_target.py")],
        "file_dep": ["dodo.py", "src/pull_fed_funds_target.py", "src/atomic_io.py", "src/settings.py"],
        "targets": PART_D_TARGET_FILES,
        # A plain `clean: True` would delete the target without the lock that
        # Part D's reader holds, so a concurrent build could fail mid-read.
        "clean": [clean_part_d_target],
    }


def task_part_d():
    """Build Figure 4 and Table 9 and check them against the paper."""
    factors = DATA / "raw/F-F_Research_Data_Factors_daily.csv"
    return {
        "actions": [[*script_action("build_part_d.py"), "--factors", str(factors)]],
        "task_dep": ["calendar_clean", "part_d_target"],
        "file_dep": [
            "dodo.py",
            factors,
            *CALENDAR_FILES,
            CLEAN / f"{TARGET_NAME}.parquet",
            "src/atomic_io.py",
            "src/build_part_d.py",
            "src/clean_fama_french.py",
            "src/clean_fomc_calendar.py",
            "src/pull_fed_funds_target.py",
            "src/reversals.py",
            "src/settings.py",
            "src/table9.py",
        ],
        "targets": [OUTPUT / "part_d" / name for name in part_d_output_names()],
        "clean": True,
    }


def part_d_report_files():
    """Return the Part D exhibits and generated statistics used by the report."""
    filenames = [
        f"figure4{panel}_{sample}.pdf"
        for sample in ("1994_2016", "1994_latest", "2017_latest") for panel in ("a", "b")
    ] + [
        "figure4a_regimes.pdf",
        "table9_1994_2008.tex", "table9_1994_2008_published.tex", "table9_1994_latest.tex",
        "table9_press_conference.tex", "part_d_regimes.tex",
        "part_d_paper_check.tex", "part_d_summary.tex",
    ]
    return [OUTPUT / "part_d" / name for name in filenames]


def table2_files(source):
    """Return the three display and results files for one Table 2 run."""
    return [OUTPUT / f"table2_{source}.{ext}" for ext in ("csv", "tex", "html")]


def task_table2_wrds_source():
    """Fetch the WRDS price cache when the requested dates are not cached."""
    return {
        "actions": [script_action("pull_table2_wrds.py")],
        "file_dep": ["src/pull_table2_wrds.py", "src/settings.py"],
        "targets": [ftse_cache_path()],
    }


def task_table2_prepare():
    """Clean and align each Table 2 input independently."""
    for source, raw, deps in (
        ("msci", author_input_path(), ["calendar_validation"]),
        ("ftse", ftse_cache_path(), ["calendar_clean", "table2_wrds_source"]),
    ):
        inputs = [
            "dodo.py", "src/prepare_table2.py", "src/atomic_io.py", "src/settings.py",
            "src/pull_table2_wrds.py", CLEAN / "fomc_calendar_daily.parquet", raw,
        ]
        if source == "msci":
            inputs.append(MANUAL / "author_reference_provenance.json")
        yield {
            "name": source,
            "actions": [script_action("prepare_table2.py", source)],
            "task_dep": deps,
            "file_dep": inputs,
            "targets": [CLEAN / f"table2_{source}.parquet"],
            "clean": True,
        }


def table2_regression_task(source):
    """Declare the common regression pipeline for one source."""
    return {
        "actions": [script_action("build_table2.py", source)],
        "task_dep": [f"table2_prepare:{source}"],
        "file_dep": ["dodo.py", "src/build_table2.py", CLEAN / f"table2_{source}.parquet"],
        "targets": table2_files(source),
        "clean": True,
    }


def task_table2_replication_check():
    """Reproduce and check all four columns against the published MSCI table."""
    return table2_regression_task("msci")


def task_table2_wrds():
    """Run the four specifications on the full and post-2016 FTSE samples."""
    task = table2_regression_task("ftse")
    task["targets"].extend([*table2_files("ftse_later"), OUTPUT / "table2_ftse_quote_gaps.csv"])
    return task


def task_table2_source_comparison():
    """Compare daily series and run matched-date regressions in the paper sample."""
    return {
        "actions": [script_action("build_table2.py", "compare")],
        "task_dep": ["table2_prepare:msci", "table2_prepare:ftse"],
        "file_dep": ["dodo.py", "src/build_table2.py", CLEAN / "table2_msci.parquet", CLEAN / "table2_ftse.parquet"],
        "targets": [
            OUTPUT / "table2_source_comparison.csv",
            OUTPUT / "table2_matched_source_regressions.csv",
            OUTPUT / "table2_source_comparison.tex",
        ],
        "clean": True,
    }


def task_table2_report():
    """Build the combined LaTeX report with the original and updated Table 2."""
    return {
        "actions": [(compile_report, ["project_report"])],
        "task_dep": ["calendar_exhibits", "table2_replication_check", "table2_wrds", "table2_source_comparison"],
        "file_dep": [
            "dodo.py", ".latexmkrc", "reports/project_report.tex", "reports/part_a_report.tex", *EXHIBIT_FILES,
            OUTPUT / "table2_msci.tex", OUTPUT / "table2_ftse.tex",
            OUTPUT / "table2_source_comparison.tex", OUTPUT / "table2_ftse_later.tex",
        ],
        "targets": [OUTPUT / "project_report.pdf"],
        "clean": True,
    }


def task_project():
    """Run the project tests, combined PDF and ChartBook."""
    return {"actions": [], "task_dep": ["run_pytest", "part_c_report", "build_chartbook_site"]}


def task_board_meetings():
    """Fetch and parse the Fed's Board discount-rate minutes."""
    return {
        "actions": [script_action("pull_board_meetings.py")],
        "task_dep": ["calendar_clean"],
        "file_dep": ["src/pull_board_meetings.py", "src/pull_fomc_sources.py", "src/atomic_io.py",
                     "src/settings.py", CLEAN / "fomc_calendar_daily.parquet"],
        "targets": [CLEAN / f"board_meetings_fed.{kind}" for kind in ("csv", "parquet")],
        "clean": True,
    }


def task_table6_prepare():
    """Build the original and reconstructed regression panels independently."""
    shared = ["src/prepare_table6.py", "src/prepare_table2.py", "src/atomic_io.py",
              "src/settings.py", CLEAN / "fomc_calendar_daily.parquet", author_input_path(),
              MANUAL / "author_reference_provenance.json"]
    for version, task_dep, file_dep, stems in (
        ("replication", ["calendar_validation"], shared, ["table6_replication"]),
        ("update", ["board_meetings"],
         [*shared, DAILY_FACTORS, CLEAN / "board_meetings_fed.parquet", "src/clean_fama_french.py"],
         ["table6_update", "table6_author_dates", "table6_board_audit"]),
    ):
        yield {
            "name": version,
            "actions": [[*script_action("prepare_table6.py"), version]],
            "task_dep": task_dep,
            "file_dep": file_dep,
            "targets": [CLEAN / f"{stem}.{kind}" for stem in stems for kind in ("csv", "parquet")],
            "clean": True,
        }


def table6_files(suffix):
    """Return the generated exhibit formats used by ChartBook and the report."""
    return [OUTPUT / f"table6_{suffix}.{kind}" for kind in ("csv", "html", "tex")]


def task_table6_replication_check():
    """Re-estimate and check the author-input version against the published table."""
    return {
        "actions": [[*script_action("build_table6.py"), "replication"]],
        "task_dep": ["table6_prepare:replication"],
        "file_dep": ["src/build_table6.py", "src/atomic_io.py", CLEAN / "table6_replication.parquet"],
        "targets": table6_files("replication"),
        "clean": True,
    }


def task_table6_update():
    """Estimate the reconstructed table and the same-period dates comparison."""
    return {
        "actions": [[*script_action("build_table6.py"), "update"]],
        "task_dep": ["table6_prepare:update"],
        "file_dep": ["src/build_table6.py", "src/atomic_io.py", CLEAN / "table6_update.parquet", CLEAN / "table6_author_dates.parquet",
                     CLEAN / "table6_board_audit.parquet"],
        "targets": [*table6_files("update"), *table6_files("date_comparison"), OUTPUT / "table6_summary.tex"],
        "clean": True,
    }


def task_table6():
    """Build all Table 6 results and verification outputs."""
    return {"actions": [], "task_dep": ["table6_replication_check", "table6_update"]}


def task_part_c_report():
    """Compile the combined report with the exhibits from all four parts."""
    interim = task_table2_report()
    return {
        "actions": [(compile_report, ["part_c_report"])],
        "task_dep": [*interim["task_dep"], "figure1", "table6", "part_d", "size_extension"],
        "file_dep": [
            *interim["file_dep"], "reports/part_c_report.tex", "reports/figure1_section.tex",
            "reports/table6_section.tex", "reports/part_d_section.tex",
            "reports/size_extension_section.tex", OUTPUT / "size_extension.tex",
            OUTPUT / "size_extension_summary.tex",
            *figure1_files(), *part_d_report_files(), OUTPUT / "table6_summary.tex",
            *[OUTPUT / f"table6_{version}.tex" for version in ("replication", "date_comparison", "update")],
            "reports/part_d_appendix.tex",
        ],
        "targets": [OUTPUT / "part_c_report.pdf"],
        "clean": True,
    }


def task_size_extension():
    """Build the raw and beta-adjusted size spreads."""
    return {
        "actions": [script_action("build_size_extension.py")],
        "task_dep": ["calendar_clean", "fama_french_factors"],
        "file_dep": [
            "dodo.py", "src/settings.py", "src/atomic_io.py",
            "src/build_size_extension.py", "src/clean_fama_french.py",
            DAILY_FACTORS, CLEAN / "fomc_calendar_daily.parquet",
            DATA / "raw/Portfolios_Formed_on_ME_daily.csv",
        ],
        "targets": [OUTPUT / name for name in (
            "size_extension.csv", "size_extension.html", "size_extension.tex",
            "size_extension_summary.tex",
        )],
        "clean": True,
    }
