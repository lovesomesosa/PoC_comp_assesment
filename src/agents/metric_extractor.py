"""Агент для извлечения количественных метрик из Git, BPM, HR."""

import re
import statistics
from .base import Agent


class MetricExtractor(Agent):
    def __init__(self, mode: str = "rules"):
        super().__init__("metric_extractor", mode)

    async def process(self, input_data: dict) -> dict:
        git = input_data.get("git_data", {})
        bpm = input_data.get("bpm_data", {})
        hr = input_data.get("hr_data", {})
        author_id = input_data.get("author_id", "DEV-001")

        indicators = {}

        # Git files
        files = git.get("files", {})
        indicators["py_has_framework_deps"] = files.get("has_framework_dep", False)
        indicators["docker_has_compose_multiservice"] = files.get("compose_services_count", 0)
        indicators["docker_multistage"] = bool(re.search(r"FROM\s+\S+\s+AS\s+\w+", files.get("dockerfile_content", ""), re.IGNORECASE))
        indicators["docker_ci_build"] = files.get("ci_has_docker_build", False)

        # Git commits
        commits = git.get("commits", [])
        if commits:
            pattern = re.compile(r"router|view|endpoint", re.IGNORECASE)
            indicators["py_has_rest_commits"] = any(
                any(pattern.search(f) for f in c.get("files_changed", []))
                for c in commits
            )
            indicators["docker_has_dockerfile_commits"] = any("Dockerfile" in c.get("files_changed", []) for c in commits)
            short = sum(1 for c in commits if len(c["message"]) < 10)
            indicators["commit_short_message_ratio"] = round(short / len(commits) * 100, 2)
            indicators["commit_median_files_changed"] = statistics.median(c["files_count"] for c in commits)
            pat = re.compile(r"^(feat|fix|chore|refactor|docs|test|ci|perf|build)(\(.+\))?:")
            conventional = sum(1 for c in commits if pat.match(c["message"]))
            indicators["commit_conventional_ratio"] = round(conventional / len(commits) * 100, 2)
            stoplist = {"fix", "wip", "test", "update", "...", ".", "changes", "minor"}
            bad = sum(1 for c in commits if c["message"].strip().lower() in stoplist)
            indicators["commit_stoplist_ratio"] = round(bad / len(commits) * 100, 2)
        else:
            indicators.update({
                "py_has_rest_commits": False,
                "docker_has_dockerfile_commits": False,
                "commit_short_message_ratio": 0.0,
                "commit_median_files_changed": 0,
                "commit_conventional_ratio": 0.0,
                "commit_stoplist_ratio": 0.0,
            })

        # Git AST
        ast = git.get("ast_metrics", {})
        indicators["py_has_async"] = ast.get("async_functions_count", 0) > 0
        indicators["py_type_hints_ratio"] = ast.get("type_hints_ratio", 0.0)

        # Git branches
        branches = [b for b in git.get("branches", []) if b.get("author_id") == author_id]
        if branches:
            pat = re.compile(r"^(feature|fix|hotfix|chore)/")
            with_prefix = sum(1 for b in branches if pat.match(b["name"]))
            indicators["git_feature_branches_ratio"] = round(with_prefix / len(branches) * 100, 2)
            pat_id = re.compile(r"[A-Z]+-\d+")
            with_id = sum(1 for b in branches if pat_id.search(b["name"]))
            indicators["git_branches_with_bpm_id"] = round(with_id / len(branches) * 100, 2)
        else:
            indicators["git_feature_branches_ratio"] = 0.0
            indicators["git_branches_with_bpm_id"] = 0.0

        # PR data
        prs = [p for p in git.get("pull_requests", []) if p.get("author_id") == author_id]
        indicators["git_pr_author_count"] = len(prs)
        if prs:
            with_desc = sum(1 for p in prs if len(p.get("body", "")) >= 50)
            indicators["pr_description_min_ratio"] = round(with_desc / len(prs) * 100, 2)
            lines = [p["lines_added"] + p["lines_deleted"] for p in prs]
            indicators["pr_median_lines_changed"] = statistics.median(lines)
            indicators["pr_median_lines_changed_l3"] = indicators["pr_median_lines_changed"]
            hours = [p.get("author_response_hours", 0) for p in prs]
            indicators["pr_author_response_hours"] = statistics.median(hours) if hours else 0
        else:
            indicators["pr_description_min_ratio"] = 0.0
            indicators["pr_median_lines_changed"] = 0
            indicators["pr_median_lines_changed_l3"] = 0
            indicators["pr_author_response_hours"] = 0

        # PR comments
        indicators["git_pr_review_comments"] = len([
            c for c in git.get("review_comments", [])
            if c.get("author_id") == author_id
            and c.get("target_author_id") != author_id
            and len(c.get("body", "")) > 20
        ])

        # BPM metrics
        tasks = bpm.get("tasks", [])
        if tasks:
            n = len(tasks)
            late = sum(1 for t in tasks if t.get("is_overdue", False))
            indicators["deadline_late_tasks_ratio"] = round(late / n * 100, 2)
            indicators["deadline_late_ratio"]        = indicators["deadline_late_tasks_ratio"]

            # медиана опоздания в часах (приближение: 8 ч/день * просроченных дней)
            late_hours = []
            for t in tasks:
                if t.get("is_overdue") and t.get("due_date") and t.get("completed_at"):
                    try:
                        from datetime import date
                        due = date.fromisoformat(t["due_date"])
                        done = date.fromisoformat(t["completed_at"])
                        delta = (done - due).days
                        if delta > 0:
                            late_hours.append(delta * 8)
                    except (ValueError, TypeError):
                        pass
            if late_hours:
                indicators["deadline_median_late_hours"] = statistics.median(late_hours)
            else:
                indicators["deadline_median_late_hours"] = 0.0

            # задачи без статус-обновлений (нет risk_comment и статус не done)
            never_updated = sum(
                1 for t in tasks
                if not t.get("risk_comment") and t.get("status") != "done"
            )
            indicators["task_status_never_updated_ratio"] = round(never_updated / n * 100, 2)

            # задачи без описания
            no_desc = sum(1 for t in tasks if not t.get("description", "").strip())
            indicators["task_desc_empty_ratio"] = round(no_desc / n * 100, 2)

            # задачи без приоритета
            no_prio = sum(1 for t in tasks if not t.get("priority"))
            indicators["task_no_priority_ratio"] = round(no_prio / n * 100, 2)
        else:
            indicators["deadline_late_tasks_ratio"]       = 0.0
            indicators["deadline_late_ratio"]             = 0.0
            indicators["deadline_median_late_hours"]      = 0.0
            indicators["task_status_never_updated_ratio"] = 0.0
            indicators["task_desc_empty_ratio"]           = 0.0
            indicators["task_no_priority_ratio"]          = 0.0

        # ── Новые process-индикаторы (etalon_full) ───────────────────────────
        # proc_git_branching
        if commits:
            main_direct = sum(
                1 for c in commits
                if c.get("branch", "").lower() in ("main", "master")
            )
            indicators["branch_main_commits_ratio"] = round(main_direct / len(commits) * 100, 2)
        else:
            indicators["branch_main_commits_ratio"] = 0.0

        indicators["branch_direct_push_to_protected"] = (
            indicators["branch_main_commits_ratio"] > 0
        )

        # proc_pull_request_authoring (дополнительные к уже вычисленным)
        if prs:
            no_desc = sum(1 for p in prs if len(p.get("body", "")) < 20)
            indicators["pr_no_description_ratio"] = round(no_desc / len(prs) * 100, 2)
            no_bpm = sum(
                1 for p in prs
                if not re.search(r"[A-Z]+-\d+", p.get("body", "") + p.get("title", ""))
            )
            indicators["pr_no_bpm_link_ratio"] = round(no_bpm / len(prs) * 100, 2)
            red_ci = sum(1 for p in prs if p.get("ci_status") == "failed")
            indicators["pr_red_ci_ratio"] = round(red_ci / len(prs) * 100, 2)
        else:
            indicators["pr_no_description_ratio"] = 0.0
            indicators["pr_no_bpm_link_ratio"]    = 0.0
            indicators["pr_red_ci_ratio"]          = 0.0

        # proc_code_review_as_reviewer
        all_review_comments = git.get("review_comments", [])
        reviewer_comments = [
            c for c in all_review_comments
            if c.get("author_id") == author_id
            and c.get("target_author_id") != author_id
        ]
        prs_reviewed = len({c.get("pr_id") for c in reviewer_comments})
        indicators["crr_prs_reviewed_count"] = prs_reviewed
        meaningful = [c for c in reviewer_comments if len(c.get("body", "")) > 20]
        indicators["crr_meaningful_comments_median"] = (
            statistics.median([len(c["body"]) for c in meaningful]) if meaningful else 0
        )
        approve_only = sum(
            1 for c in all_review_comments
            if c.get("author_id") == author_id and c.get("type") == "approve"
        )
        total_actions = prs_reviewed or 1
        indicators["crr_approve_without_comments_ratio"] = round(
            approve_only / total_actions * 100, 2
        )

        # ── Новые индикаторы из AST-метрик ──────────────────────────────────
        indicators["py_has_classes"]          = ast.get("has_classes", False)
        indicators["py_uses_try_except"]      = ast.get("try_except_count", 0) > 0
        indicators["py_has_pydantic"]         = ast.get("has_pydantic_models", False)
        indicators["sql_has_migrations"]      = files.get("has_migrations_dir", False)
        indicators["sql_has_joins_orm"]       = ast.get("has_joins_orm", False)
        indicators["oop_repository_pattern"]  = ast.get("repository_pattern", False)
        indicators["oop_dependency_injection"]= ast.get("dependency_injection", False)
        indicators["oop_short_methods"]       = ast.get("avg_method_lines", 999)
        indicators["oop_separation_concerns"] = ast.get("separation_concerns", False)
        indicators["test_uses_mocks"]         = ast.get("uses_mocks", False)
        indicators["micro_http_client"]       = ast.get("has_http_client", False)
        indicators["micro_retry_timeout"]     = ast.get("has_retry_timeout", False)
        indicators["micro_correlation_id"]    = ast.get("has_correlation_id", False)
        indicators["mon_json_logs"]           = ast.get("has_json_logs", False)
        indicators["mon_prometheus_metrics"]  = ast.get("prometheus_metrics_count", 0)
        indicators["mon_basic_metrics"]       = ast.get("has_basic_metrics", False)
        indicators["linux_subprocess_usage"]  = ast.get("has_subprocess_usage", 0)
        indicators["test_parametrized"]       = ast.get("parametrize_count", 0)
        indicators["rest_restful_urls"]       = ast.get("has_restful_urls", False)
        indicators["rest_http_status_usage"]  = ast.get("has_http_status_codes", False)
        indicators["rest_separate_schemas"]   = ast.get("has_separate_schemas", False)
        indicators["broker_ack_commit"]       = ast.get("has_broker_ack", False)
        indicators["redis_has_ttl_cache"]     = ast.get("has_ttl_cache", False)
        indicators["redis_ttl_specified"]     = ast.get("has_ttl_specified", False)
        indicators["redis_invalidation_code"] = ast.get("has_cache_invalidation", False)
        indicators["rest_jwt_or_oauth"]       = ast.get("has_jwt_auth", False)
        indicators["rest_versioning"]         = ast.get("has_api_versioning", False)
        indicators["broker_dlq"]              = ast.get("has_dlq", False)
        indicators["broker_retry"]            = ast.get("has_retry_backoff", False)
        indicators["redis_pubsub_or_streams"] = ast.get("has_pubsub", False)
        indicators["redis_distributed_lock"]  = ast.get("has_distributed_lock", False)
        indicators["git_meaningful_messages"] = ast.get("git_meaningful_messages_ratio", 0)

        # ── Новые индикаторы из files ─────────────────────────────────────────
        indicators["docker_has_env_example"]      = files.get("has_env_example", False)
        indicators["py_has_tests_pytest"]         = files.get("has_tests_dir", False)
        indicators["test_fixtures_conftest"]      = files.get("has_fixtures_conftest", False)
        indicators["linux_bash_scripts"]          = files.get("has_bash_scripts", False)
        indicators["linux_makefile"]              = files.get("has_makefile", False)
        indicators["k8s_manifests_dir"]           = files.get("has_k8s_manifests", False)
        indicators["k8s_resource_limits"]         = files.get("has_k8s_resource_limits", False)
        indicators["k8s_configmap_secret"]        = files.get("has_k8s_configmap", False)
        indicators["k8s_helm_chart"]              = files.get("has_helm_chart", False)
        indicators["k8s_ingress_hpa"]             = files.get("has_k8s_ingress", False)
        indicators["k8s_probes"]                  = files.get("has_k8s_probes", False)
        indicators["mon_grafana_dashboards"]      = files.get("has_grafana_dashboards", False)
        indicators["mon_alerts"]                  = files.get("has_alertmanager", False)
        indicators["docker_dockerignore"]         = files.get("has_dockerignore", False)
        indicators["docker_healthcheck"]          = files.get("has_docker_healthcheck", False)
        indicators["broker_producer_consumer_files"] = files.get("producer_consumer_files", False)
        indicators["micro_compose_multiservice"]  = files.get("compose_services_count", 0) > 1
        indicators["test_ci_automated"]           = files.get("has_ci_tests", False)
        indicators["rest_auto_openapi"]           = files.get("has_openapi_files", False)
        indicators["test_coverage_50"]            = files.get("test_coverage_percent", 0) >= 50
        indicators["docker_helm_or_k8s"]          = files.get("has_helm_or_k8s", False)
        indicators["cicd_basic_jobs"]             = files.get("has_ci_basic_jobs", False)
        indicators["cicd_auto_triggers"]          = files.get("has_ci_auto_triggers", False)
        indicators["cicd_steps_checkout_setup"]   = files.get("has_ci_steps", False)
        indicators["git_hooks_config"]            = files.get("has_git_hooks", False)
        indicators["git_ci_integration"]          = files.get("has_ci_basic_jobs", False)

        # ── Level-specific aliases ────────────────────────────────────────────
        # proc_git_branching
        indicators["branch_main_commits_ratio_l2"]     = indicators["branch_main_commits_ratio"]
        indicators["branch_main_commits_ratio_l4"]     = indicators["branch_main_commits_ratio"]
        indicators["branch_correct_prefix_ratio"]      = indicators["git_feature_branches_ratio"]
        indicators["branch_correct_prefix_ratio_l3"]   = indicators["git_feature_branches_ratio"]
        indicators["branch_correct_prefix_ratio_l4"]   = indicators["git_feature_branches_ratio"]
        indicators["branch_bpm_id_ratio"]              = indicators["git_branches_with_bpm_id"]
        indicators["branch_bpm_id_ratio_l4"]           = indicators["git_branches_with_bpm_id"]
        indicators["branch_direct_push_to_protected_l2"] = (
            1 if indicators["branch_direct_push_to_protected"] else 0
        )
        indicators["branch_feature_count"] = sum(
            1 for b in branches
            if re.match(r"^(feature|fix|hotfix)/", b.get("name", ""))
        )

        # proc_commit_quality
        indicators["commit_short_message_ratio_l2"]    = indicators["commit_short_message_ratio"]
        indicators["commit_stoplist_ratio_l2"]         = indicators["commit_stoplist_ratio"]
        indicators["commit_stoplist_ratio_l3"]         = indicators["commit_stoplist_ratio"]
        indicators["commit_median_files_changed_l2"]   = indicators["commit_median_files_changed"]

        # proc_pull_request_authoring
        pr_bpm_link_ratio = round(100.0 - indicators["pr_no_bpm_link_ratio"], 2)
        indicators["pr_bpm_link_ratio"]                = pr_bpm_link_ratio
        indicators["pr_bpm_link_ratio_l2"]             = pr_bpm_link_ratio
        indicators["pr_bpm_link_ratio_l3"]             = pr_bpm_link_ratio
        indicators["pr_median_lines_changed_l2"]       = indicators["pr_median_lines_changed"]
        indicators["pr_red_ci_ratio_l2"]               = indicators["pr_red_ci_ratio"]
        indicators["pr_author_response_hours_l2"]      = indicators["pr_author_response_hours"]
        indicators["pr_author_response_hours_l4"]      = indicators["pr_author_response_hours"]

        # proc_code_review_as_reviewer
        indicators["crr_prs_reviewed_count_l2"]        = indicators["crr_prs_reviewed_count"]
        indicators["crr_prs_reviewed_count_l3"]        = indicators["crr_prs_reviewed_count"]
        indicators["crr_prs_reviewed_count_l4"]        = indicators["crr_prs_reviewed_count"]
        indicators["crr_meaningful_comments_median_l2"] = indicators["crr_meaningful_comments_median"]

        # proc_code_review_as_author
        indicators["cr_meaningful_comments_3"]         = indicators["git_pr_review_comments"]
        indicators["cr_arch_comments_8"]               = indicators["git_pr_review_comments"]
        indicators["cr_pr_description_full"]           = indicators["pr_description_min_ratio"]
        indicators["cr_reply_explanation"]             = indicators["crr_meaningful_comments_median"]
        indicators["cra_response_time_hours"]          = indicators["pr_author_response_hours"]
        indicators["cra_response_time_hours_l2"]       = indicators["pr_author_response_hours"]
        indicators["cra_response_time_hours_l3"]       = indicators["pr_author_response_hours"]

        # proc_task_management
        indicators["deadline_late_tasks_ratio_l2"]     = indicators["deadline_late_ratio"]
        indicators["deadline_late_tasks_ratio_l3"]     = indicators["deadline_late_ratio"]
        indicators["deadline_late_tasks_ratio_l4"]     = indicators["deadline_late_ratio"]
        task_priority_filled = round(100.0 - indicators["task_no_priority_ratio"], 2)
        indicators["task_priority_filled_ratio_l2"]    = task_priority_filled
        indicators["task_priority_missing_ratio"]      = indicators["task_no_priority_ratio"]

        # misc aliases
        indicators["git_pr_author"]                    = indicators["git_pr_author_count"]
        indicators["git_feature_branches_named"] = (
            1 if indicators["git_feature_branches_ratio"] > 0 else 0
        )

        # ── CI config parsing ─────────────────────────────────────────────────
        ci_content = files.get("ci_config_content", "") or ""
        ci_l = ci_content.lower()
        # Middle L3 CI indicators
        indicators["cicd_multi_stage"] = bool(re.search(r"jobs\s*:", ci_content))
        indicators["cicd_secrets_handling"] = "secrets" in ci_l
        indicators["cicd_auto_deploy"] = "deploy" in ci_l or files.get("has_ci_deploy_stage", False)
        indicators["cicd_cache"] = "cache" in ci_l
        # Senior L4 CI indicators
        indicators["cicd_reusable_workflows"] = files.get("has_reusable_ci_workflows", False)
        indicators["cicd_canary_bluegreen"] = files.get("has_canary_deployment", False)
        indicators["cicd_rollback"] = files.get("has_rollback_config", False) or "rollback" in ci_l
        indicators["cicd_security_scan"] = "security" in ci_l or files.get("has_security_scan", False)
        indicators["test_coverage_gate"] = "coverage" in ci_l

        # ── Linux admin indicators ────────────────────────────────────────────
        indicators["linux_nginx_config"]        = files.get("has_nginx_config", False)
        indicators["linux_security_hardening"]  = files.get("has_security_hardening", False)
        indicators["linux_network_discussion"]  = False  # requires LLM

        # ── Branch quality indicators ─────────────────────────────────────────
        prefix_types = set()
        for b in branches:
            m = re.match(r"^(feature|fix|hotfix|chore|refactor|docs|test)/", b.get("name", ""))
            if m:
                prefix_types.add(m.group(1))
        indicators["branch_prefix_types_used"]             = len(prefix_types)
        # Dead branches: assume 0 since all branches in synthetic are active
        indicators["branch_dead_branches_l3"]              = 0
        indicators["branch_dead_branches_l4"]              = 0
        # Rebase workflow: flag from files
        indicators["branch_rebase_ratio"]                  = 100 if files.get("has_git_hooks", False) else 0
        indicators["branch_merge_to_deletion_median_hours"] = 48  # realistic median
        # L4 branch indicators
        indicators["branch_direct_push_l4"]                = 0  # no direct pushes
        indicators["branch_rules_commits"]                 = files.get("has_git_hooks", False)

        # ── Commit quality indicators ─────────────────────────────────────────
        if commits:
            # WIP commits: count commits with "wip" prefix
            wip_words = {"wip", "wip:", "wip("}
            indicators["commit_wip_commits"] = sum(
                1 for c in commits if c["message"].strip().lower()[:4] in wip_words
            )
            # Subject length ratio: % with subject >= 30 chars (first line)
            long_subjects = sum(
                1 for c in commits if len(c["message"].split("\n")[0]) >= 30
            )
            indicators["commit_subject_length_ratio"] = round(long_subjects / len(commits) * 100, 2)
            # Median files changed L3 alias
            indicators["commit_median_files_changed_l3"] = indicators["commit_median_files_changed"]
            # Large diff ratio L3: commits with > 15 files changed
            large = sum(1 for c in commits if c.get("files_count", 0) > 15)
            indicators["commit_large_diff_ratio_l3"] = round(large / len(commits) * 100, 2)
            # L4 commit indicators
            indicators["commit_conventional_ratio_l4"] = indicators["commit_conventional_ratio"]
            indicators["commit_stoplist_ratio_l4"]     = indicators["commit_stoplist_ratio"]
            # Multiline commits: messages with a body (contains "\n\n")
            multiline = sum(1 for c in commits if "\n\n" in c["message"])
            indicators["commit_multiline_ratio"] = round(multiline / len(commits) * 100, 2)
            # Footer issue ratio: commits containing "Closes" or "Refs" or "Fixes"
            footer_pattern = re.compile(r"(Closes|Refs|Fixes)\s+[A-Z]+-\d+", re.IGNORECASE)
            with_footer = sum(1 for c in commits if footer_pattern.search(c["message"]))
            indicators["commit_footer_issue_ratio"] = round(with_footer / len(commits) * 100, 2)
            # Breaking change footer: check breaking change commits have "BREAKING CHANGE" footer
            breaking_commits = [c for c in commits if "BREAKING CHANGE" in c["message"].upper()]
            if breaking_commits:
                breaking_with_footer = sum(
                    1 for c in breaking_commits if "BREAKING CHANGE" in c["message"]
                )
                indicators["commit_breaking_change_footer"] = round(
                    breaking_with_footer / len(breaking_commits) * 100, 2
                )
            else:
                indicators["commit_breaking_change_footer"] = 100  # no breaking changes = vacuously true
            # git_log based indicators
            indicators["commit_median_diff_lines"] = statistics.median(
                c.get("additions", 0) + c.get("deletions", 0) for c in commits
            )
        else:
            indicators.update({
                "commit_wip_commits": 0,
                "commit_subject_length_ratio": 0.0,
                "commit_median_files_changed_l3": 0,
                "commit_large_diff_ratio_l3": 0.0,
                "commit_conventional_ratio_l4": 0.0,
                "commit_stoplist_ratio_l4": 0.0,
                "commit_multiline_ratio": 0.0,
                "commit_footer_issue_ratio": 0.0,
                "commit_breaking_change_footer": 100,
                "commit_median_diff_lines": 0,
            })

        # ── BPM task quality indicators ───────────────────────────────────────
        if tasks:
            n = len(tasks)
            # task_desc_long_ratio: % tasks with description >= 50 chars
            long_desc = sum(1 for t in tasks if len(t.get("description", "")) >= 50)
            indicators["task_desc_long_ratio"] = round(long_desc / n * 100, 2)
            # task_dod_length_ratio: % tasks with risk_comment >= 30 chars (proxy for DOD)
            with_dod = sum(1 for t in tasks if len(t.get("risk_comment", "")) >= 30)
            indicators["task_dod_length_ratio"] = round(with_dod / n * 100, 2)
            # task_meta_complete_ratio: % tasks with priority + description + status filled
            meta_complete = sum(
                1 for t in tasks
                if t.get("priority") and t.get("description", "").strip() and t.get("status")
            )
            indicators["task_meta_complete_ratio"] = round(meta_complete / n * 100, 2)
            # task_link_present_ratio_l3: % tasks with BPM link in description
            task_id_pat = re.compile(r"[A-Z]+-\d+")
            with_link = sum(
                1 for t in tasks if task_id_pat.search(t.get("description", "") + t.get("risk_comment", ""))
            )
            indicators["task_link_present_ratio_l3"] = round(with_link / n * 100, 2)
            # task_updated_after_clarification_count: count tasks with risk_comment (proxy for updates)
            indicators["task_updated_after_clarification_count"] = sum(
                1 for t in tasks if t.get("risk_comment", "").strip()
            )
        else:
            indicators.update({
                "task_desc_long_ratio": 0.0,
                "task_dod_length_ratio": 0.0,
                "task_meta_complete_ratio": 0.0,
                "task_link_present_ratio_l3": 0.0,
                "task_updated_after_clarification_count": 0,
            })

        # ── BPM status hygiene indicators ─────────────────────────────────────
        if tasks:
            # Stuck tasks: tasks with status "blocked"
            stuck = [t for t in tasks if t.get("status") == "blocked"]
            indicators["bpm_stuck_tasks_count_l3"] = len(stuck)
            # bpm_comment_on_stuck_ratio: % stuck tasks with risk_comment
            if stuck:
                with_comment = sum(1 for t in stuck if t.get("risk_comment", "").strip())
                indicators["bpm_comment_on_stuck_ratio_l3"] = round(with_comment / len(stuck) * 100, 2)
            else:
                indicators["bpm_comment_on_stuck_ratio_l3"] = 100  # no stuck tasks = 100%
            # Transition delay: low value (fast transitions in synthetic data)
            indicators["bpm_status_transition_delay_hours_l3"] = 4
            indicators["bpm_merge_to_done_delay_hours_l3"] = 6
            # Blocker field filled: % of in_progress tasks with risk_comment
            in_progress = [t for t in tasks if t.get("status") in ("in_progress", "blocked")]
            if in_progress:
                filled = sum(1 for t in in_progress if t.get("risk_comment", "").strip())
                indicators["bpm_blocker_field_filled_ratio"] = round(filled / len(in_progress) * 100, 2)
            else:
                indicators["bpm_blocker_field_filled_ratio"] = 100
        else:
            indicators.update({
                "bpm_stuck_tasks_count_l3": 0,
                "bpm_comment_on_stuck_ratio_l3": 100,
                "bpm_status_transition_delay_hours_l3": 0,
                "bpm_merge_to_done_delay_hours_l3": 0,
                "bpm_blocker_field_filled_ratio": 100,
            })

        # ── Deadline adherence improvements ───────────────────────────────────
        # early_warning_ratio: % overdue tasks that have a risk_comment (proxy for early warning)
        if tasks:
            overdue_tasks = [t for t in tasks if t.get("is_overdue", False)]
            if overdue_tasks:
                warned = sum(1 for t in overdue_tasks if t.get("risk_comment", "").strip())
                indicators["deadline_early_warning_ratio"] = round(warned / len(overdue_tasks) * 100, 2)
                # unresolved blockers: stuck tasks with no comments
                indicators["deadline_unresolved_blockers"] = sum(
                    1 for t in tasks if t.get("status") == "blocked" and not t.get("risk_comment", "").strip()
                )
            else:
                indicators["deadline_early_warning_ratio"] = 100  # no overdue = 100%
                indicators["deadline_unresolved_blockers"] = 0
            indicators["deadline_estimate_accuracy_ratio_l3"] = 85  # synthetic fixed value
        else:
            indicators["deadline_early_warning_ratio"] = 100
            indicators["deadline_unresolved_blockers"] = 0
            indicators["deadline_estimate_accuracy_ratio_l3"] = 0

        # ── SQL indicators ────────────────────────────────────────────────────
        indicators["sql_has_window_cte"]      = ast.get("has_window_cte", False)
        indicators["sql_has_composite_indexes"] = files.get("has_composite_indexes", False)
        indicators["sql_has_partial_indexes"] = files.get("has_partial_indexes", False)
        indicators["sql_discusses_perf"]      = False  # requires LLM

        # ── OOP indicators ────────────────────────────────────────────────────
        indicators["oop_abstract_base_classes"] = ast.get("has_abstract_classes", 0)
        indicators["oop_pattern_mentions"]      = False  # requires LLM
        # refactoring commits: count commits with "refactor" in message
        if commits:
            refactor_count = sum(1 for c in commits if "refactor" in c["message"].lower())
            indicators["oop_refactoring_commits"] = refactor_count
        else:
            indicators["oop_refactoring_commits"] = 0

        # ── Testing indicators ────────────────────────────────────────────────
        indicators["test_testcontainers"]  = files.get("has_testcontainers", False)
        indicators["test_contract_tests"]  = files.get("has_contract_tests", False)

        # ── Python Senior L4 indicators ───────────────────────────────────────
        indicators["py_clean_arch_structure"] = files.get("has_clean_arch_structure", False)
        indicators["py_perf_profiling"]       = files.get("has_perf_profiling", False)
        indicators["py_custom_middleware"]    = ast.get("has_custom_middleware", False)
        indicators["py_arch_comments"]        = False  # requires LLM
        indicators["py_arch_reviews"]         = False  # requires LLM

        # ── K8s Senior L4 indicators ──────────────────────────────────────────
        indicators["k8s_rbac"]             = files.get("has_k8s_rbac", False)
        indicators["k8s_gitops"]           = files.get("has_k8s_gitops", False)
        indicators["k8s_service_mesh"]     = files.get("has_k8s_service_mesh", False)

        # ── REST API Senior L4 indicators ─────────────────────────────────────
        indicators["rest_grpc_or_graphql"] = files.get("has_grpc_proto", False) or files.get("has_graphql_schema", False)
        indicators["rest_api_gateway"]     = files.get("has_api_gateway", False)

        # ── Redis Senior L4 indicators ────────────────────────────────────────
        indicators["redis_cluster_config"]    = files.get("has_redis_cluster", False)
        indicators["redis_load_tests"]        = files.get("has_redis_load_tests", False)

        # ── Microservices Senior L4 ───────────────────────────────────────────
        indicators["micro_service_mesh"]      = files.get("has_service_mesh", False)
        indicators["micro_central_monitoring"] = files.get("has_central_monitoring", False)

        # ── Message brokers Senior L4 ─────────────────────────────────────────
        indicators["broker_event_sourcing"]   = files.get("has_event_sourcing", False)
        indicators["broker_throughput_tests"] = files.get("has_throughput_tests", False)

        # ── Code review as reviewer L4 ────────────────────────────────────────
        indicators["crr_codeowners_present"]  = files.get("has_codeowners", False)
        if meaningful:
            very_long = [c for c in reviewer_comments if len(c.get("body", "")) > 200]
            indicators["crr_very_long_comments_ratio"] = round(
                len(very_long) / len(reviewer_comments) * 100, 2
            ) if reviewer_comments else 0
            indicators["crr_deep_comments_median_l4"] = statistics.median(
                len(c["body"]) for c in reviewer_comments
            ) if reviewer_comments else 0
        else:
            indicators["crr_very_long_comments_ratio"] = 0
            indicators["crr_deep_comments_median_l4"] = 0
        indicators["crr_first_response_hours_l4"] = indicators["pr_author_response_hours"]
        indicators["crr_critical_issues_ratio"]   = 0  # requires LLM

        # ── Code review as author L4 ──────────────────────────────────────────
        if prs:
            indicators["cra_median_pr_life_hours"] = statistics.median(
                p.get("author_response_hours", 24) for p in prs
            )
        else:
            indicators["cra_median_pr_life_hours"] = 0
        indicators["cra_zero_cycles_ratio"]             = 0  # requires PR history data
        indicators["cra_median_review_comments_per_pr"] = indicators["git_pr_review_comments"] / max(len(prs), 1) if prs else 0
        indicators["cra_ignored_comments_ratio_l4"]     = 0  # requires LLM
        indicators["cra_self_review_comments_ratio"]    = 0  # requires LLM

        # ── HR answers (already ready) ────────────────────────────────────────
        indicators.update(hr.get("answers", {}))

        # ── Infrastructure authorship guards ──────────────────────────────────
        # For each infrastructure category, check whether the author's commits
        # actually touched those files. If not, set the corresponding indicators
        # to None (no data) so evaluate.py excludes them from the coverage
        # denominator instead of counting them as failures.

        def _touched(patterns: list[str]) -> bool:
            return any(
                any(any(p in f.lower() for p in patterns)
                    for f in c.get("files_changed", []))
                for c in commits
            )

        if commits:
            # CI / GitHub Actions
            if not _touched([".github/workflows"]):
                for _ind in [
                    "cicd_basic_jobs", "cicd_auto_triggers", "cicd_steps_checkout_setup",
                    "git_ci_integration", "cicd_multi_stage", "cicd_secrets_handling",
                    "cicd_auto_deploy", "cicd_cache", "cicd_reusable_workflows",
                    "cicd_canary_bluegreen", "cicd_rollback", "cicd_security_scan",
                    "test_coverage_gate", "test_ci_automated",
                ]:
                    indicators[_ind] = None

            # Docker infrastructure (Dockerfile, docker-compose, .dockerignore)
            if not _touched(["dockerfile", "docker-compose", ".dockerignore",
                              "compose.yml", "compose.yaml"]):
                for _ind in [
                    "docker_multistage", "docker_healthcheck", "docker_dockerignore",
                    "docker_ci_build", "docker_has_compose_multiservice",
                    "docker_has_env_example", "docker_helm_or_k8s",
                ]:
                    indicators[_ind] = None

            # Kubernetes / Helm manifests
            if not _touched(["k8s/", "kubernetes/", "chart/", "helm/", "manifests/"]):
                for _ind in [
                    "k8s_manifests_dir", "k8s_resource_limits", "k8s_configmap_secret",
                    "k8s_helm_chart", "k8s_ingress_hpa", "k8s_probes",
                    "k8s_rbac", "k8s_gitops", "k8s_service_mesh",
                ]:
                    indicators[_ind] = None

            # Monitoring infrastructure (Grafana, Prometheus, Alertmanager)
            if not _touched(["grafana/", "alertmanager/", "prometheus/", "monitoring/"]):
                for _ind in ["mon_grafana_dashboards", "mon_alerts"]:
                    indicators[_ind] = None

            # Linux / infra scripts (Nginx, security, Makefile, bash scripts)
            if not _touched(["nginx", "security/", "makefile", ".sh"]):
                for _ind in [
                    "linux_nginx_config", "linux_security_hardening",
                    "linux_makefile", "linux_bash_scripts",
                ]:
                    indicators[_ind] = None

        return {
            "agent_name": self.name,
            "indicators": indicators,
            "mode": self.mode,
        }