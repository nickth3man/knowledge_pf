# Test Baseline & Quality Assurance Plan

## Current Test Status

**Execution Summary:**
- **Total Tests:** 79
- **Passed:** 62 (78.5%)
- **Failed:** 17 (21.5%)
- **Command:** `python -m pytest --tb=short -v`
- **Execution Time:** ~3.55s

## Test Categories

### ✅ Passing Test Suites (62 tests)

#### Unit Tests (`tests/test_utils.py`)
- `test_call_llm_fallback_contains_prompt` - LLM fallback behavior validation
- `test_chunk_and_embed_dimensions` - Text chunking and embedding validation
- `test_log_change_appends_history` - Change logging functionality
- `test_persist_entry_core_and_dynamic` - Persistence operations
- `test_planned_updates_helpers` - Update planning utilities
- `test_query_session_helpers` - Query session management
- `test_queue_verification_helper` - Verification queue operations
- `test_removal_queue_helpers` - Content removal utilities
- `test_research_query_pipeline` - Research pipeline integration
- `test_score_source_range` - Source credibility scoring
- `test_search_and_fetch_pipeline` - Search and content fetching
- `test_utc_now_format` - Time utility formatting

#### Integration Tests (`tests/test_flows.py`)
- `test_initial_flow_bootstraps_core_entries` - Initial research flow validation
- `test_query_flow_logs_answer` - Query handling flow validation

#### CLI Tests (`tests/test_cli_behavior.py`)
- `test_cli_help_output` - Help text consistency
- `test_cli_initial_flow_output_structure` - Initial flow execution
- `test_cli_invalid_flow_error` - Error handling for invalid flows
- `test_cli_master_flow_output_structure` - Master flow execution
- `test_cli_missing_topic_error` - Topic validation
- `test_cli_query_flow_with_question` - Query flow with questions
- `test_cli_flow_execution_preserves_shared_state` - State preservation
- `test_cli_multiple_goals_handled` - Multiple coverage goals

#### CLI Integration Tests (`tests/test_cli_integration.py`)
- `test_get_flow_factory_invalid_flow` - Flow factory validation
- `test_get_flow_factory_valid_flows` - Flow factory coverage
- `test_cli_subprocess_*` (10 tests) - CLI subprocess execution
- `test_cli_flow_selection_coverage` - Flow selection validation
- `test_cli_error_*` (4 tests) - Error handling scenarios

#### Comprehensive Functionality Tests (`tests/test_comprehensive_functionality.py`)
- `TestSharedStateIntegrity` (7 tests) - Shared state structure validation
- `TestFlowIntegration` (3 tests) - Flow orchestration
- `TestNodeBehavior` (2 tests) - Node processing
- `TestDataContracts` (2 tests) - Data contract compliance
- `TestErrorHandling` (1 test) - Error handling (partial)

### ❌ Failing Test Suites (17 tests)

#### CLI Integration Issues (6 tests)
```
tests/test_cli_integration.py::TestCLIInterface::test_main_function_creates_shared_state
tests/test_cli_integration.py::TestCLIInterface::test_main_function_empty_goals
tests/test_cli_integration.py::TestCLIInterface::test_main_function_with_question
tests/test_cli_integration.py::TestCLIOutputValidation::test_cli_main_execution_output
tests/test_cli_integration.py::TestCLIErrorScenarios::test_cli_with_empty_topic
tests/test_cli_integration.py::TestCLIErrorScenarios::test_cli_with_special_characters_in_topic
```
**Root Cause:** `create_shared_state` function not being called in the main function, suggesting architectural coupling issues.

#### Node Error Handling Issues (4 tests)
```
tests/test_node_behaviors.py::TestNodeErrorHandling::test_credibility_node_handles_scoring_failure
tests/test_node_behaviors.py::TestNodeErrorHandling::test_discovery_node_handles_search_failure
tests/test_node_behaviors.py::TestNodeErrorHandling::test_ingest_node_handles_fetch_failure
tests/test_comprehensive_functionality.py::TestErrorHandling::test_source_fetch_error_handling
```
**Root Cause:** Error handling logic in nodes not properly implemented, leading to unhandled exceptions instead of graceful degradation.

#### Flow Decision Logic Issues (2 tests)
```
tests/test_node_behaviors.py::TestGapAnalysisNodes::test_gap_analysis_node_detects_gaps
tests/test_node_behaviors.py::TestQueryNodes::test_coverage_decision_node_needs_research
```
**Root Cause:** LLM-based decision nodes returning unexpected FlowActions, indicating prompt engineering or fallback issues.

#### Data Flow Integration Issues (5 tests)
```
tests/test_node_behaviors.py::TestDiscoveryNodes::test_discover_sources_node_processes_results
tests/test_node_behaviors.py::TestDiscoveryNodes::test_source_credibility_node_threshold_filtering
tests/test_node_behaviors.py::TestDiscoveryNodes::test_source_ingest_node_empty_content_filtering
tests/test_node_behaviors.py::TestNodeIntegration::test_discovery_to_ingest_data_flow
tests/test_node_behaviors.py::TestNodeIntegration::test_ingest_to_credibility_data_flow
```
**Root Cause:** Data transformation issues in the discovery → ingestion → credibility pipeline.

## Quality Assurance Strategy

### Pre-Refactoring Requirements
1. **Fix Critical Test Failures** - Resolve the 17 failing tests before modularization
2. **Establish Regression Baseline** - Ensure all tests pass consistently
3. **Performance Benchmarking** - Record execution times and memory usage
4. **Behavioral Snapshot** - Document exact CLI outputs and flow behaviors

### Refactoring Quality Gates
1. **Zero Regression Policy** - All existing tests must pass after each refactoring step
2. **Behavioral Parity** - CLI outputs and flow behaviors must remain identical
3. **Performance Parity** - Execution time and resource usage within 10% of baseline
4. **Code Quality Standards** - Maintain or improve cyclomatic complexity, maintainability index

### Post-Refactoring Validation
1. **Comprehensive Regression Suite** - Run all tests across multiple environments
2. **Integration Testing** - Validate end-to-end flows with real data scenarios
3. **Performance Validation** - Confirm benchmarks meet or exceed baseline
4. **Documentation Update** - Update all architectural documentation

## Risk Mitigation

### Rollback Strategy
- **Git Branching:** Each module extraction on a feature branch with revert capability
- **Incremental Commits:** Small, atomic changes that can be individually reverted
- **Backup Baselines:** Preserve working test baselines before each major change

### Monitoring & Alerts
- **Test Failure Alerts:** Immediate notification of any test regression
- **Performance Monitoring:** Automated checks for performance degradation
- **Code Quality Gates:** Pre-commit hooks for style and complexity checks

## Success Criteria

### Functional Parity
- [ ] All 79 tests pass consistently
- [ ] CLI interface behavior unchanged
- [ ] Flow execution results identical
- [ ] Error handling graceful and consistent

### Quality Improvements
- [ ] Cyclomatic complexity reduced by 20%
- [ ] Module cohesion increased (lower coupling)
- [ ] Test coverage maintained or improved
- [ ] Documentation comprehensive and current

### Performance Targets
- [ ] Test execution time within baseline ±10%
- [ ] Memory usage within baseline ±15%
- [ ] No performance regressions in production scenarios

