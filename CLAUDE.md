<!-- GSD:project-start source:PROJECT.md -->
## Project

**Paper 3 降AI处理**

使用 BunnyScholar Humanizer API 对学术论文（DST与交通事故的 difference-in-differences 研究）进行降AI处理，降低AI检测分数，然后重新编译PDF。最终创建一个全局可复用的 humanizer skill。

**Core Value:** 论文正文经过 API 处理后，AI 检测分数显著降低，同时保留所有学术内容（公式、引用、统计数字、LaTeX 结构）的完整性和正确性。

### Constraints

- **API 限制**: 每次请求 20-500 英文字符，需要合理分块和限频
- **LaTeX 完整性**: 所有 LaTeX 命令必须正确保留，编译不能报错
- **术语保护**: personalTerms 必须覆盖所有领域术语，防止 API 篡改专业词汇
- **分块策略**: 不截断句子或段落，按自然语句边界分块
<!-- GSD:project-end -->

<!-- GSD:stack-start source:codebase/STACK.md -->
## Technology Stack

## Languages
- Python 3.14 - Data processing, analysis, visualization, web scraping
- R 4.x - Regression discontinuity design (RDD) estimation and statistical analysis
- LaTeX (Elsevier CAS template) - Academic paper typesetting
- Shell/Bash - Utility scripts for automation
- JSON - API responses, configuration data, results serialization
- CSV - Data storage and exchange
- PDF - Figure and document output
## Runtime
- Python 3.14.3 (via Homebrew: `/opt/homebrew/opt/python@3.14/bin`)
- R 4.x (not explicitly versioned in scripts but inferred from package requirements)
- LaTeX distribution (MacTeX or similar for macOS)
- pip (Python) - for Python package installation
- Conda/venv (.venv directory present at `/Users/leida/Cline/social_media_paper_3/.venv`)
- R package manager (via CRAN)
- Location: `/Users/leida/Cline/social_media_paper_3/.venv`
- Configuration: `.venv/pyvenv.cfg` with Python 3.14.3
- `include-system-site-packages = false`
## Frameworks & Core Libraries
- pandas 3.0.2 - Data manipulation and analysis
- numpy 2.4.4 - Numerical computing
- scipy 1.17.1 - Scientific computing (stats module)
- statsmodels 0.14.6 - Statistical modeling and hypothesis testing
- rdrobust (Python) - Regression discontinuity design estimation
- scikit-learn 1.8.0 - Machine learning utilities, preprocessing
- matplotlib 3.10.8 - 2D plotting and figure generation
- contourpy 1.3.3 - Contour line algorithms (matplotlib dependency)
- pillow 12.2.0 - Image processing
- requests 2.33.1 - HTTP requests for API data fetching
- urllib3 2.6.3 - HTTP client (requests dependency)
- rdrobust - Robust regression discontinuity estimation
- ggplot2 - Data visualization
- dplyr - Data manipulation
- readr - Data reading
- sandwich - Robust covariance matrix estimation
- lmtest - Hypothesis testing (covariance matrices)
- jsonlite - JSON I/O (for results serialization)
## Supporting Libraries
- python-dateutil 2.9.0 - Date/time utilities
- pytz (implied) - Timezone handling (via dateutil)
- joblib 1.5.3 - Parallel computing and caching
- patsy 1.0.2 - Statistical formula language for R-style models
- packaging 26.0 - Package metadata handling
- six 1.17.0 - Python 2/3 compatibility (legacy support)
- charset-normalizer 3.4.7 - Character encoding detection
- idna 3.11 - Internationalized domain names
- certifi 2026.2.25 - Root SSL certificates
## Configuration Files
- `.venv/pyvenv.cfg` - Virtual environment configuration
- Python 3.14 paths and site-packages isolation configured
- `paper/main.tex` - Primary paper LaTeX document
- `paper/cas-dc.cls` - Elsevier CAS double-column document class
- `paper/cas-sc.cls` - Elsevier CAS single-column class
- `paper/cas-common.sty` - CAS common styles
- `paper/cas-model2-names.bst` - Bibliography style (natbib)
- No explicit configuration file; package loading via `requireNamespace()` with CRAN fallback
- Scripts auto-install missing packages from `https://cloud.r-project.org`
## Key Directories & Outputs
- `/data/reddit_pushshift/` - Downloaded Reddit posts (Arctic Shift API)
- `/data/crashes/` - Police-reported crash data from city open data portals
- `/data/weather/` - NOAA/Open-Meteo weather data
- `/data/fars/` - NHTSA Fatality Analysis Reporting System data
- `/data/analysis/` - Processed panels and analysis datasets (CSV format)
- `/data/processed/` - Intermediate processed files
- `/scripts/` - 28+ numbered Python/R analysis scripts
- `/figures/` - Generated matplotlib/ggplot2 PNG and PDF plots
- `/results/` - Analysis outputs (CSV, JSON results files, bandwidth sensitivity tables)
- `/paper/` - LaTeX source and compiled PDF manuscript
- `/review-stage/` - Review-ready manuscripts and supporting materials
## Platform Requirements
- macOS (Darwin 24.6.0) - Build and deployment platform
- Homebrew Python 3.14 installation
- R runtime (CRAN-compatible)
- LaTeX distribution (MacTeX or Homebrew cask)
- Python 3.14 with virtual environment isolation
- Internet connectivity required for:
- R 4.x compatible
- CRAN package repository access
- Reddit data: ~multiple GB across 12 subreddits × 14 years × 6 months
- Crash data: ~100 MB - 1 GB per city
- Weather data: ~100-500 KB per city
- FARS: ~500+ MB for 375,658 fatal crash records
- Figures: ~100s MB (PDF + PNG sets)
## Production Requirements
- Python 3.14 (exact version match recommended)
- R 4.x with specific package versions pinned
- LaTeX with CAS template support
- All data APIs accessible or data cached locally
- No pip/requirements.txt currently; dependencies installed via `.venv` with pinned versions
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

## Naming Patterns
- Sequential numeric prefix: `01_download_reddit.py`, `02_download_crashes.py`, `05_full_analysis.py`
- Descriptive names after prefix: `19_reidentification.py`, `27_fars_am_robustness.py`
- Pattern: `[nn]_[description].py`
- Purpose: Numerical prefix indicates execution order; descriptive suffix clarifies purpose
- snake_case throughout codebase
- Descriptive action verbs: `get_dst_dates()`, `download_subreddit_month()`, `build_reddit_panel()`, `parse_reddit_data()`
- Utility functions: `did_clustered()`, `did_regression()`, `did_reddit()`
- Pattern: descriptive, often combining verb + noun: `build_panel()`, `load_crashes()`, `prep_did()`
- snake_case: `crash_panel`, `reddit_agg`, `daily`, `all_results`, `city_year`
- Aggregated data prefixed with source: `reddit_commute`, `crash_total`, `weather_pooled`
- Temporary/working variables: `sub`, `df`, `dummies_dow`, `X_parts`
- Event tracking: `dst_type`, `is_weekend`, `days_from_dst`, `city_year`
- UPPER_CASE: `BASE_DIR`, `OUTPUT_DIR`, `RESULTS_DIR`, `FIGURES_DIR`
- Categorical lists: `CITY_SUBS`, `TRANSPORT_SUBS`, `ALL_SUBS`
- Paths: `REDDIT_FILE`, `CRASH_DIR`, `WEATHER_DIR`
- Parameters: `MAX_WINDOW = 21`, `START_YEAR = 2012`, `END_YEAR = 2025`
- No formal class definitions found in codebase (analysis-focused code)
- DataFrame naming: `crash_panel`, `reddit`, `weather` (descriptive, lowercase)
- Regex patterns prefixed with source: `COMMUTE_KEYWORDS`, `SAFETY_KEYWORDS`
## Code Style
- No explicit formatter configured (no `.black`, `.flake8`, or `.pylintrc` files)
- Standard Python style inferred from code:
- No linter configuration detected
- Warnings suppressed: `warnings.filterwarnings('ignore')` used in most analysis scripts
- Low_memory parameter used in pandas reads: `pd.read_csv(..., low_memory=False)` to suppress pandas warnings
- Module-level docstrings: All scripts have opening docstrings explaining purpose
- Function docstrings: Present but minimal (one-line or brief)
- Example from `05_full_analysis.py`:
- Example from `04_build_panel.py`:
## Import Organization
- All scripts use `BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")`
- Subdirectories consistently referenced as:
- Pattern: Use `pathlib.Path` with `/` operator for cross-platform paths
## Error Handling
- Try-except blocks for file operations: `try: df = pd.read_csv(...) except (json.JSONDecodeError, Exception): continue`
- Graceful degradation: File existence checks before reading:
- Low_memory suppression: `low_memory=False` in pandas reads to prevent mixed-type warnings
- Encoding fallback: Try UTF-8, fall back to latin-1:
- HTTP retry logic: Exponential backoff with `max_retries` parameter in download functions
- Null handling: `.fillna(0)`, `.dropna(subset=[...])`, `.clip(lower=1)` for division safety
## Logging & Printing
- Progress indicators: `print("Loading Reddit data...")`, `print(f"  NYC: {len(daily)} days")`
- Section headers: `print("="*60)`, `print("STEP 1: Load FARS accident data")`
- Data quality checks: `print(f"Total: {len(accidents):,} fatal crashes")`
- Summary statistics: `print(f"Avg commute posts/day: {daily['reddit_commute'].mean():.1f}")`
- Formatted output: f-strings with decimal precision for floats: `.1f`, `.2f`
- Status messages with count formatting: `:,` for thousands separators
## Comments
- Major section headers (marked with `# ========== [SECTION] ==========`)
- Algorithm explanation (e.g., DST date calculation logic)
- Data source documentation (e.g., "Spring: 2nd Sunday of March")
- Non-obvious transformations (e.g., keyword matching logic)
- Minimal inline comments for obvious operations (PEP 20: "code should be readable")
- Not used (Python codebase, not TypeScript)
- Module-level and function docstrings in """ """ format
- One-line docstrings preferred for simple functions
## Function Design
- Small functions: 10-30 lines typical for utility functions
- Medium functions: 40-80 lines for aggregation/analysis steps
- Large functions: Analysis scripts contain 200+ line procedural sequences (not extracted into functions)
- Philosophy: Quick-and-dirty research scripts prioritize readability over modularity
- Required parameters only, no excessive optional arguments
- Keyword arguments with defaults: `max_retries=3`, `bw=14`, `weather_controls=False`
- Pattern: Core params required, robustness/tuning params optional
- Dictionaries for structured results: `{"coef": float, "se": float, "pval": float, "n": int}`
- DataFrames for multi-row results
- Implicit returns (side effects): Write to CSV, save to JSON
- Single return type per function (consistent)
## Module Design
- All scripts are self-contained analysis pipelines
- No explicit module structure or imports between scripts
- Each script is independent and runnable: `python scripts/05_full_analysis.py`
- Functions within scripts are internal utilities, not intended for external import
- No barrel files (`__init__.py`) detected
- Directory structure is flat: all scripts in `/scripts/` directory
## Matplotlib/Visualization Conventions
- Named colors defined at module top: `BLUE = '#2166AC'`, `RED = '#B2182B'`
- Consistent across figures: 12-city dataset uses fixed color scheme
- Pattern: RdBu-inspired palette for treatment/control visualization
## Statistics & Modeling Conventions
- `sm.OLS()` for linear regression (statsmodels)
- Covariance types: `cov_type='HC1'` (robust), `cov_type='cluster'` with `cov_kwds={'groups': col}`
- Fixed effects: `pd.get_dummies()` with `drop_first=True` to avoid collinearity
- Parameter extraction: `.params["varname"]`, `.bse["varname"]`, `.pvalues["varname"]`
- Filter to analysis window: `data[(data["is_weekend"]==0) & (abs(data["days_from_dst"])<=bw)]`
- Binary indicators: `((condition)).astype(float)` for regression compatibility
- Aggregation: `.groupby()` with `.agg({col: "func"})` pattern
- Missing data: `.fillna(0)` for counts, `.fillna(method='ffill')` not used
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

## Pattern Overview
- **Modular stage-based design**: Each analysis stage (download, aggregate, estimate, visualize) is a separate numbered Python or R script
- **Reproducible workflow**: Full pipeline from raw data sources to published figures documented in git history
- **Multi-source heterogeneous data**: Combines Reddit posts (Arctic Shift API), police crash records (city open data portals), weather data (NOAA), and national fatal crash data (FARS)
- **Pooled and stratified analyses**: Data aggregated to daily pooled level across cities for statistical power, with city/state stratification for robustness
- **Difference-in-differences (DiD) design**: Compares DST-observing jurisdictions against non-observing controls (Tempe AZ, Arizona, Hawaii)
## Layers
- Purpose: Download raw data from external APIs and open data sources
- Location: `scripts/01_*.py`, `scripts/02_*.py`, `scripts/03_*.py`, `scripts/21_*.py`
- Contains: API clients for Reddit (Arctic Shift), NYC/Chicago crashes (Socrata), weather (NOAA/Open-Meteo), FARS (NHTSA)
- Depends on: External APIs, network connectivity
- Used by: Data preprocessing layer
- Example files: `scripts/01_download_reddit.py` (Reddit via Arctic Shift API), `scripts/02_download_crashes.py` (Socrata API), `scripts/03_download_weather.py` (Open-Meteo), `scripts/25_fars_analysis.py` (NHTSA FARS)
- Purpose: Parse raw JSON/CSV, extract relevant features (commute keywords, crash times), aggregate to daily pooled level
- Location: `scripts/04_*.py`, `scripts/01b_*.py`, `scripts/16_*.py`, `scripts/20_*.py`
- Contains: Feature extraction (regex-based keyword matching), temporal aggregation, missing value handling
- Depends on: Raw data files in `data/`
- Used by: Panel construction and analysis layers
- Example files: `scripts/01b_reddit_daily_counts.py` (daily Reddit counts), `scripts/04_build_panel.py` (panel merge), `scripts/20_reddit_restructure.py` (data restructuring)
- Purpose: Merge multi-source datasets, define DST event variables (dates, running variable, indicators)
- Location: `scripts/04_build_panel.py`, `scripts/05_full_analysis.py` (early section)
- Contains: DST date calculation (2nd Sunday March, 1st Sunday November), event indicators, running variable (days_from_dst)
- Depends on: Aggregated data from preprocessing layer
- Used by: Statistical estimation layer
- Output: `data/analysis/dst_rdd_panel.csv` (city-day analysis panel)
- Purpose: Run regression discontinuity design (RDD), difference-in-differences (DiD), event studies, robustness checks
- Location: `scripts/05_rd_estimation.R` (primary RDD), `scripts/22_expanded_did_analysis.py` (DiD), `scripts/25_fars_analysis.py` (national FARS DiD)
- Contains: RD estimation via `rdrobust`, OLS/IV regressions, pre-trend tests, bandwidth sensitivity, placebo tests
- Depends on: Analysis panel from construction layer
- Used by: Results aggregation and visualization layers
- Example files: `scripts/05_rd_estimation.R` (sharp RDD on city data), `scripts/25_fars_analysis.py` (national fatal crash DiD), `scripts/27_fars_am_robustness.py` (morning crash robustness)
- Purpose: Collect regression outputs, coefficient estimates, confidence intervals, sensitivity analyses into structured format
- Location: Various scripts output to `results/` directory
- Contains: JSON summary files (`enhanced_results.json`, `full_results.json`), CSV tables (`event_study_coefs.csv`, `bandwidth_sensitivity_enhanced.csv`)
- Depends on: Estimation layer outputs
- Used by: Visualization and publication layers
- Purpose: Generate publication-quality figures and paper components
- Location: `scripts/08_figures.py`, `scripts/11_improved_figures.py`, `scripts/24_new_figures.py`, `scripts/26_fars_figures.py`, `scripts/28_fars_am_event_study_fig.py`
- Contains: matplotlib-based plotting, figure assembly for multi-panel display
- Depends on: Results JSON/CSV files and analysis panel
- Used by: LaTeX paper compilation
- Output: PDF/PNG figures saved to `figures/`
- Purpose: Compile narrative, tables, figures into final manuscript
- Location: `paper/main.tex` (Elsevier CAS template), `paper/references.bib`
- Contains: LaTeX source with embedded citations, figure includes, table directives
- Depends on: Generated figures from visualization layer, BibTeX references
- Used by: pdflatex compilation → final PDF
## Data Flow
- Panel state: Stored as single CSV file `data/analysis/dst_rdd_panel.csv` (not in-memory)
- Results state: Stored as JSON dict and CSV tables in `results/`
- Intermediate outputs: Minimal—each script is idempotent (checks for existing outputs)
## Key Abstractions
- Purpose: Represents a daylight saving time transition (spring-forward or fall-back)
- Examples: 2023 spring-forward on 2023-03-12, 2023 fall-back on 2023-11-05
- Pattern: Defined by date + type (spring_forward | fall_back) + year; running variable (days_from_dst) centered at 0 = DST date
- Purpose: Unified daily observation containing all outcomes, covariates, event indicators
- File: `data/analysis/dst_rdd_panel.csv` (or equivalent multi-year versions)
- Columns: date, city, subreddit, commute_posts, total_posts, safety_posts, total_crashes, am_crashes (6-10 AM), pm_crashes (16-19 UTC), tmax, tmin, precip, wind_max, days_from_dst, post_dst, dst_type, dst_year, dow, is_weekend, etc.
- Used in: RD estimation, DiD construction
- Purpose: Binary classification of Reddit posts as commute-relevant or safety-relevant
- Pattern: Regex keyword matching on post title/text (COMMUTE_KEYWORDS, SAFETY_KEYWORDS in `scripts/04_build_panel.py`)
- Pattern: Applied during daily aggregation phase
- Purpose: Indicates which jurisdiction observes DST
- Non-DST controls: Tempe AZ (city-level analysis), Arizona + Hawaii (FARS state-level analysis)
- DST observers: NYC, Chicago, LA, Seattle, Boston, Denver, Portland, SF, DC, Philadelphia, Atlanta, Minneapolis (city-level); other 48 states (FARS)
## Entry Points
- Location: `scripts/01_download_reddit.py`, `scripts/02_download_crashes.py`, `scripts/03_download_weather.py`
- Triggers: Manual run via `python scripts/01_download_reddit.py` (or orchestrator)
- Responsibilities: Download raw data, handle rate limiting, store in `data/` directory
- Location: `scripts/04_build_panel.py` → `scripts/05_full_analysis.py` → `scripts/05_rd_estimation.R` (or `scripts/22_expanded_did_analysis.py`)
- Triggers: Sequential execution; each script checks for prerequisites
- Responsibilities: Build panels, run estimation, save results
- Location: `scripts/25_fars_analysis.py`
- Triggers: Runs independently (downloads FARS data first)
- Responsibilities: FARS download + state-day panel construction + DiD estimation
- Location: `scripts/08_figures.py`, `scripts/24_new_figures.py`, `scripts/26_fars_figures.py`
- Triggers: Run after estimation complete
- Responsibilities: Load results, create matplotlib figures, save to `figures/`
- Location: `paper/main.tex`
- Triggers: `pdflatex main.tex` (or `latexmk`)
- Responsibilities: Include figures, compile narrative and references to PDF
## Error Handling
- **Data download failures**: If API returns 429 (rate limit), script sleeps and retries (up to 3 times in `scripts/01_download_reddit.py`)
- **Missing source data**: Script skips missing source files (e.g., if Chicago crashes unavailable, NYC analysis proceeds without it)
- **JSON parse errors**: Caught and logged; corrupted files skipped during panel build
- **Regression estimation failures**: If RDD fails (e.g., no observations in bandwidth), output NaN or "NA" in results JSON
## Cross-Cutting Concerns
- Panel consistency checks: counts of observations pre/post DST
- Pre-trend tests: F-test for parallel trends (Section sec:methods in paper)
- Bandwidth sensitivity: robustness across multiple bandwidths stored in results CSV
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->
## Project Skills

No project skills found. Add skills to any of: `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`, or `.github/skills/` with a `SKILL.md` index file.
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
