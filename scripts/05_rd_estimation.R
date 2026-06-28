#!/usr/bin/env Rscript
#
# DST RDD Estimation
# Sharp RDD using rdrobust on the city-day panel
#
# Outcomes:
#   A) Reddit commute post count (pooled across cities)
#   B) Traffic crash count (pooled across cities)
#
# Running variable: days_from_dst (centered at 0 = DST Sunday)
# Cutoff: 0
#

# Install packages if needed
for (pkg in c("rdrobust", "ggplot2", "dplyr", "readr", "systemfit", "sandwich", "lmtest")) {
  if (!requireNamespace(pkg, quietly = TRUE)) {
    install.packages(pkg, repos = "https://cloud.r-project.org")
  }
}

library(rdrobust)
library(ggplot2)
library(dplyr)
library(readr)
library(sandwich)
library(lmtest)

# --- Config ---
BASE_DIR <- "/Users/leida/Cline/social_media_paper_3"
PANEL_FILE <- file.path(BASE_DIR, "data/analysis/dst_rdd_panel.csv")
RESULTS_DIR <- file.path(BASE_DIR, "results")
FIGURES_DIR <- file.path(BASE_DIR, "figures")

dir.create(RESULTS_DIR, showWarnings = FALSE, recursive = TRUE)
dir.create(FIGURES_DIR, showWarnings = FALSE, recursive = TRUE)

# --- Load Data ---
cat("Loading panel data...\n")
panel <- read_csv(PANEL_FILE, show_col_types = FALSE)

cat(sprintf("Panel: %d rows, %d columns\n", nrow(panel), ncol(panel)))
cat(sprintf("Cities: %d\n", n_distinct(panel$city)))
cat(sprintf("Events: %d\n", n_distinct(panel$event_id)))

# --- Aggregate to daily pooled level ---
# Pool all cities per day for power
daily_pooled <- panel %>%
  group_by(date, days_from_dst, post_dst, dst_type, dst_year, dow, is_weekend) %>%
  summarise(
    commute_posts = sum(commute_posts, na.rm = TRUE),
    total_posts = sum(total_posts, na.rm = TRUE),
    total_crashes = sum(total_crashes, na.rm = TRUE),
    am_crashes = sum(am_crashes, na.rm = TRUE),
    ped_cyclist = sum(ped_cyclist_involved, na.rm = TRUE),
    tmax = mean(tmax, na.rm = TRUE),
    tmin = mean(tmin, na.rm = TRUE),
    precip = mean(precip, na.rm = TRUE),
    n_cities = n(),
    .groups = "drop"
  ) %>%
  mutate(
    commute_per_1k = commute_posts / pmax(total_posts, 1) * 1000,
    log_crashes = log1p(total_crashes),
    log_commute = log1p(commute_posts)
  )

cat(sprintf("\nPooled daily: %d observations\n", nrow(daily_pooled)))
cat(sprintf("Avg commute posts/day: %.1f\n", mean(daily_pooled$commute_posts)))
cat(sprintf("Avg crashes/day: %.1f\n", mean(daily_pooled$total_crashes)))

# ============================================================
# 1. SPRING FORWARD ANALYSIS (Primary)
# ============================================================
cat("\n=== SPRING FORWARD RDD ===\n")

spring <- daily_pooled %>% filter(dst_type == "spring_forward")
cat(sprintf("Spring observations: %d\n", nrow(spring)))

# --- 1a. Crash RDD ---
cat("\n--- Crash RDD (Spring) ---\n")
if (sum(spring$total_crashes > 0) > 20) {
  rd_crash_spring <- rdrobust(
    y = spring$total_crashes,
    x = spring$days_from_dst,
    c = 0,
    kernel = "triangular",
    bwselect = "mserd"
  )
  cat(summary(rd_crash_spring))

  # Save crash RD plot
  pdf(file.path(FIGURES_DIR, "fig1_rd_crash_spring.pdf"), width = 8, height = 5)
  rdplot(
    y = spring$total_crashes,
    x = spring$days_from_dst,
    c = 0,
    title = "RD Plot: Traffic Crashes around Spring DST Transition",
    x.label = "Days from DST (Spring Forward)",
    y.label = "Daily Crash Count (Pooled Cities)"
  )
  dev.off()
  cat("  Figure saved: fig1_rd_crash_spring.pdf\n")
} else {
  cat("  WARNING: Insufficient crash data for RDD\n")
  rd_crash_spring <- NULL
}

# --- 1b. AM Crash RDD ---
cat("\n--- AM Crash RDD (Spring, 6-10 AM) ---\n")
if (sum(spring$am_crashes > 0) > 20) {
  rd_am_spring <- rdrobust(
    y = spring$am_crashes,
    x = spring$days_from_dst,
    c = 0,
    kernel = "triangular",
    bwselect = "mserd"
  )
  cat(summary(rd_am_spring))

  pdf(file.path(FIGURES_DIR, "fig1b_rd_am_crash_spring.pdf"), width = 8, height = 5)
  rdplot(
    y = spring$am_crashes,
    x = spring$days_from_dst,
    c = 0,
    title = "RD Plot: AM Crashes (6-10 AM) around Spring DST",
    x.label = "Days from DST (Spring Forward)",
    y.label = "Daily AM Crash Count"
  )
  dev.off()
} else {
  rd_am_spring <- NULL
}

# --- 1c. Reddit Commute RDD ---
cat("\n--- Reddit Commute RDD (Spring) ---\n")
if (sum(spring$commute_posts > 0) > 20) {
  rd_reddit_spring <- rdrobust(
    y = spring$commute_posts,
    x = spring$days_from_dst,
    c = 0,
    kernel = "triangular",
    bwselect = "mserd"
  )
  cat(summary(rd_reddit_spring))

  pdf(file.path(FIGURES_DIR, "fig2_rd_reddit_spring.pdf"), width = 8, height = 5)
  rdplot(
    y = spring$commute_posts,
    x = spring$days_from_dst,
    c = 0,
    title = "RD Plot: Reddit Commute Posts around Spring DST",
    x.label = "Days from DST (Spring Forward)",
    y.label = "Daily Commute Post Count (Pooled)"
  )
  dev.off()
  cat("  Figure saved: fig2_rd_reddit_spring.pdf\n")
} else {
  cat("  WARNING: Insufficient Reddit data for RDD\n")
  rd_reddit_spring <- NULL
}

# ============================================================
# 2. FALL BACK ANALYSIS (Falsification / Symmetry)
# ============================================================
cat("\n=== FALL BACK RDD ===\n")

fall <- daily_pooled %>% filter(dst_type == "fall_back")

if (nrow(fall) > 20) {
  # Crash
  if (sum(fall$total_crashes > 0) > 20) {
    rd_crash_fall <- rdrobust(
      y = fall$total_crashes,
      x = fall$days_from_dst,
      c = 0, kernel = "triangular", bwselect = "mserd"
    )
    cat("\n--- Crash RDD (Fall) ---\n")
    cat(summary(rd_crash_fall))
  }

  # Reddit
  if (sum(fall$commute_posts > 0) > 20) {
    rd_reddit_fall <- rdrobust(
      y = fall$commute_posts,
      x = fall$days_from_dst,
      c = 0, kernel = "triangular", bwselect = "mserd"
    )
    cat("\n--- Reddit Commute RDD (Fall) ---\n")
    cat(summary(rd_reddit_fall))
  }
}

# ============================================================
# 3. ROBUSTNESS: Multiple Bandwidths
# ============================================================
cat("\n=== BANDWIDTH SENSITIVITY (Spring) ===\n")

bw_results <- data.frame()
for (h in c(5, 7, 10, 14, 21)) {
  # Crash
  sub <- spring %>% filter(abs(days_from_dst) <= h)
  if (nrow(sub) > 10 && sum(sub$total_crashes > 0) > 5) {
    rd_c <- tryCatch(
      rdrobust(y = sub$total_crashes, x = sub$days_from_dst, c = 0,
               kernel = "triangular", h = h),
      error = function(e) NULL
    )
    if (!is.null(rd_c)) {
      bw_results <- rbind(bw_results, data.frame(
        bandwidth = h,
        outcome = "crashes",
        coef = rd_c$coef[1],
        se = rd_c$se[3],  # robust SE
        pval = rd_c$pv[3],
        n = nrow(sub)
      ))
    }
  }

  # Reddit
  if (nrow(sub) > 10 && sum(sub$commute_posts > 0) > 5) {
    rd_r <- tryCatch(
      rdrobust(y = sub$commute_posts, x = sub$days_from_dst, c = 0,
               kernel = "triangular", h = h),
      error = function(e) NULL
    )
    if (!is.null(rd_r)) {
      bw_results <- rbind(bw_results, data.frame(
        bandwidth = h,
        outcome = "reddit",
        coef = rd_r$coef[1],
        se = rd_r$se[3],
        pval = rd_r$pv[3],
        n = nrow(sub)
      ))
    }
  }
}

cat("\nBandwidth sensitivity results:\n")
print(bw_results)

# ============================================================
# 4. PLACEBO TEST: Non-commute topics
# ============================================================
cat("\n=== PLACEBO TEST ===\n")

# Use total_posts - commute_posts as placebo outcome
spring$non_commute <- spring$total_posts - spring$commute_posts
if (sum(spring$non_commute > 0) > 20) {
  rd_placebo <- tryCatch(
    rdrobust(
      y = spring$non_commute,
      x = spring$days_from_dst,
      c = 0, kernel = "triangular", bwselect = "mserd"
    ),
    error = function(e) NULL
  )
  if (!is.null(rd_placebo)) {
    cat("Placebo (non-commute posts):\n")
    cat(summary(rd_placebo))
  }
}

# ============================================================
# 5. SAVE RESULTS
# ============================================================

results <- list()

if (!is.null(rd_crash_spring)) {
  results$spring_crash <- list(
    coef = rd_crash_spring$coef[1],
    se_robust = rd_crash_spring$se[3],
    pval_robust = rd_crash_spring$pv[3],
    bw = rd_crash_spring$bws[1],
    n_eff = rd_crash_spring$N_h[1] + rd_crash_spring$N_h[2]
  )
}

if (!is.null(rd_reddit_spring)) {
  results$spring_reddit <- list(
    coef = rd_reddit_spring$coef[1],
    se_robust = rd_reddit_spring$se[3],
    pval_robust = rd_reddit_spring$pv[3],
    bw = rd_reddit_spring$bws[1],
    n_eff = rd_reddit_spring$N_h[1] + rd_reddit_spring$N_h[2]
  )
}

results$bandwidth_sensitivity <- bw_results

# Save as JSON
results_json <- jsonlite::toJSON(results, auto_unbox = TRUE, pretty = TRUE)
writeLines(results_json, file.path(RESULTS_DIR, "rd_results.json"))

# Save bandwidth sensitivity as CSV
write_csv(bw_results, file.path(RESULTS_DIR, "bandwidth_sensitivity.csv"))

cat("\n=== DONE ===\n")
cat(sprintf("Results saved to: %s\n", RESULTS_DIR))
cat(sprintf("Figures saved to: %s\n", FIGURES_DIR))

# --- Summary ---
cat("\n=== EXECUTIVE SUMMARY ===\n")
if (!is.null(rd_crash_spring)) {
  cat(sprintf("Spring Crash RD: coef=%.2f, robust p=%.4f\n",
              rd_crash_spring$coef[1], rd_crash_spring$pv[3]))
}
if (!is.null(rd_reddit_spring)) {
  cat(sprintf("Spring Reddit RD: coef=%.2f, robust p=%.4f\n",
              rd_reddit_spring$coef[1], rd_reddit_spring$pv[3]))
}
if (!is.null(rd_crash_spring) && !is.null(rd_reddit_spring)) {
  ratio <- rd_reddit_spring$coef[1] / rd_crash_spring$coef[1]
  cat(sprintf("Discourse/Crash ratio: %.2f\n", ratio))
  if (abs(ratio) > 1) {
    cat("→ Social media AMPLIFIES the real safety shock\n")
  } else {
    cat("→ Social media ATTENUATES the real safety shock\n")
  }
}
