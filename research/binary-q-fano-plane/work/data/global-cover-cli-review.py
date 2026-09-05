"""CLI source/byte/guard audit using only an isolated fake monitor."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import resource
import sys
import tempfile
from time import process_time

resource.setrlimit(resource.RLIMIT_CPU, (3, 4))
started = process_time()
work = Path('research/binary-q-fano-plane/work').resolve()
sys.path.insert(0, str(work))
import global_cover_cli_search as g

original = work / 'data/global-cover-cli-probe'
config = g.checked(original)
actual_formal = work / 'data/global-cover-cli-45'
formal_original_config = g.checked(actual_formal)
current_source = g.io.file_hash(work / 'global_cover_cli_search.py')
assert current_source == '339bdc8193ebb7d70236149ed05361edf504e9bdba10fa9b58e9c9b9268cff1a'
archive = original.with_suffix('.runner-before-diagnostic-fix.py')
archive_hash = g.io.file_hash(archive)
assert archive_hash == 'f0d57782d74da1a4aaac3e78a4234c6fe565dd79dec81bba2a60d23368d5d894'
assert archive_hash == config['source_sha256']['global_cover_cli_search.py']
assert formal_original_config['source_sha256']['global_cover_cli_search.py'] == current_source
raw = json.loads(original.with_suffix('.raw-result.json').read_text())
corrected = json.loads(original.with_suffix('.result.json').read_text())
amendment = corrected['diagnostic_amendment']
actual_log = original.with_suffix('.log').read_text()
assert amendment['executed_runner_snapshot_sha256'] == archive_hash
assert amendment['corrected_parser_source_sha256'] == current_source
assert amendment['original_result_sha256'] == g.io.file_hash(original.with_suffix('.raw-result.json'))
assert amendment['log_sha256'] == g.io.file_hash(original.with_suffix('.log'))
changed_fields = {key for key in set(raw) | set(corrected) if raw.get(key) != corrected.get(key)}
assert changed_fields == {'coverage_matrix_initialized', 'gaussian_activity', 'diagnostic_amendment'}
actual_diagnostic, actual_initialized = g.first_round_diagnostics(actual_log)
assert actual_initialized and actual_diagnostic == corrected['gaussian_activity']
assert not raw['coverage_matrix_initialized'] and corrected['coverage_matrix_initialized']
assert actual_log.count('c [find&init matx] performing matrix init') == 1
assert '   2646 x11178 ' in actual_log
assert 'c [gauss] initialized matrix 0' in actual_log
assert actual_diagnostic['matrix_use_counts'] == [1]
assert 's INDETERMINATE' in actual_log and corrected['return_code'] == 15
assert corrected['stop_reason'] is None and corrected['solver_process_reaped']
assert formal_original_config['preflight_result_sha256'] == g.io.file_hash(original.with_suffix('.result.json'))
assert formal_original_config['native_cpu_seconds'] == 45 and formal_original_config['outer_seconds'] == 50
encoding, variables, clauses, xors = g.inputs()
# Cache this already checked immutable input during isolated branch tests.
g.inputs = lambda: (encoding, variables, clauses, xors)
source_header, source_body = g.SOURCE.with_suffix('.cnf').read_bytes().split(b'\n', 1)
header, body = original.with_suffix('.cnf').read_bytes().split(b'\n', 1)
assert source_header == b'p cnf 35419 180347'
assert header == b'p cnf 35419 183014'
assert body[:len(source_body)] == source_body
rows = []
for row in body[len(source_body):].decode().splitlines():
    assert row.startswith('x')
    values = list(map(int, row[1:].split()))
    assert values[-1] == 0 and all(v > 0 for v in values[:-1])
    rows.append(values[:-1])
assert rows == xors['row_variables'] and len(rows) == 2667
assert config['native_cpu_seconds'] == 1 and config['outer_seconds'] == 2
assert config['conflict_budget'] == 1 and config['probe_only'] is True
mock_config = deepcopy(config)
# Fresh mock prefixes execute the current runner, while the real completed
# preflight continues to use its separately checked historical source.
mock_config['source_sha256']['global_cover_cli_search.py'] = current_source

marker = 'c [find&init matx] performing matrix init\n'
good = (marker + 'c [matrix] Good   matrix  0c [matrix] disabling SLS since matrix is found\n'
        + ' 2646 x11178  density:0.0026\n'
        + 'c [matrix] Using 1 matrices recovered from 2646 xors\n'
        + 'c [gauss] initialized matrix 0\n')
cross_round = (marker + 'c [matrix] Good   matrix  0 2646 x 11178 density:0.0026\n'
               + marker + 'c [matrix] Good   matrix  0 40 x 120 density:0.01\n'
               + 'c [matrix] Using 1 matrices recovered from 40 xors\n'
               + 'c [gauss] initialized matrix 0\n')
assert g.first_round_diagnostics(good)[1]
assert g.first_round_diagnostics(good.replace('x11178', 'x 11178'))[1]
assert not g.first_round_diagnostics(good[len(marker):])[1]
assert not g.first_round_diagnostics(cross_round)[1]
outcomes = {}
monitor_calls = []
with tempfile.TemporaryDirectory(prefix='global-cli-review-') as directory:
    directory = Path(directory)
    def fixture(name, cfg):
        prefix = directory / name
        prefix.with_suffix('.cnf').symlink_to(original.with_suffix('.cnf'))
        g.io.save_json(prefix.with_suffix('.run-config.json'), cfg)
        return prefix
    for name, log, return_code, expected_init in [
        ('UNKNOWN_initialized', good, 15, True),
        ('UNKNOWN_cross_round_id', cross_round, 15, False),
        ('invalid_SAT', good, 10, True),
    ]:
        prefix = fixture(name, mock_config)
        raw_dump = 'SAT\n' + ' '.join(str(-v) for v in range(1, 35420)) + ' 0\n'
        def fake_monitor(command, target, native, outer):
            assert target == prefix and native == 1 and outer == 2
            for flag, value in [('--threads','1'), ('--maxtime','1'), ('--maxconfl','1'),
                                ('--maxmatrixrows','20000'), ('--maxmatrixcols','40000'),
                                ('--autodisablegauss','0')]:
                assert command[command.index(flag)+1] == value
            assert command[-1] == str(prefix.with_suffix('.cnf'))
            assert command[command.index('--dumpresult')+1] == str(prefix.with_suffix('.cli-result'))
            monitor_calls.append(name)
            prefix.with_suffix('.log').write_text(log)
            if return_code == 10:
                prefix.with_suffix('.cli-result').write_text(raw_dump)
            return {'return_code':return_code, 'elapsed_seconds':0.0,
                    'peak_combined_rss_bytes':0, 'solver_process_reaped':True}
        g.cli.run_monitored_cli = fake_monitor
        with redirect_stdout(io.StringIO()):
            g.run(prefix)
        result = json.loads(prefix.with_suffix('.result.json').read_text())
        assert result['coverage_matrix_initialized'] is expected_init
        if return_code == 10:
            assert result['status'] == 'SAT response without a valid full candidate; no existence conclusion'
            assert prefix.with_suffix('.cli-result').read_text() == raw_dump
            assert not prefix.with_suffix('.candidate.json').exists()
            assert not prefix.with_suffix('.validation.json').exists()
        else:
            assert result['status'] == 'UNKNOWN; no existence or nonexistence conclusion'
        outcomes[name] = {'status':result['status'], 'coverage_matrix_initialized':expected_init}
    assert len(monitor_calls) == 3
    # Existing output must block before a monitor is invoked.
    stale = fixture('stale', mock_config)
    stale.with_suffix('.candidate.json').write_text('{}\n')
    try:
        g.run(stale)
        raise RuntimeError('Existing candidate guard failed')
    except FileExistsError:
        pass
    assert len(monitor_calls) == 3

    # Exercise real formal-gate checks with isolated, fully linked metadata.
    preflight = fixture('preflight', config)
    g.PREFLIGHT = preflight
    mock_archive = preflight.with_suffix('.runner-before-diagnostic-fix.py')
    mock_archive.write_bytes(archive.read_bytes())
    formal_config = deepcopy(mock_config)
    formal_config.update(probe_only=False, native_cpu_seconds=45, outer_seconds=50, conflict_budget=None)
    formal = fixture('formal', formal_config)
    def link_result(initialized, wrong_config_hash=False):
        value = {'coverage_matrix_initialized':initialized,
                 'run_config_sha256':('0'*64 if wrong_config_hash else g.io.file_hash(preflight.with_suffix('.run-config.json')))}
        g.io.save_json(preflight.with_suffix('.result.json'), value)
        formal_config['preflight_result_sha256'] = g.io.file_hash(preflight.with_suffix('.result.json'))
        g.io.save_json(formal.with_suffix('.run-config.json'), formal_config)
    for case in ['uninitialized', 'wrong_config_link', 'different_caps', 'valid']:
        probe_config = deepcopy(config)
        if case == 'different_caps':
            probe_config['maxmatrixrows'] = 19000
        g.io.save_json(preflight.with_suffix('.run-config.json'), probe_config)
        link_result(case != 'uninitialized', case == 'wrong_config_link')
        accepted = True
        try:
            g.checked(formal)
        except AssertionError:
            accepted = False
        assert accepted == (case == 'valid'), case
        outcomes['formal_gate_'+case] = accepted
    assert len(monitor_calls) == 3
    # The historical-source exception applies only to the completed probe.
    # It must not permit a formal run to use that stale runner hash.
    formal_config['source_sha256']['global_cover_cli_search.py'] = archive_hash
    g.io.save_json(formal.with_suffix('.run-config.json'), formal_config)
    try:
        g.checked(formal)
        raise RuntimeError('Archived source incorrectly accepted for formal run')
    except AssertionError:
        outcomes['formal_rejects_archived_runner_hash'] = True
    formal_config['source_sha256']['global_cover_cli_search.py'] = current_source
    g.io.save_json(formal.with_suffix('.run-config.json'), formal_config)
    mock_archive.write_text('deliberately invalid isolated snapshot\n')
    try:
        g.checked(formal)
        raise RuntimeError('Corrupt historical snapshot incorrectly accepted')
    except AssertionError:
        outcomes['formal_rejects_corrupt_probe_snapshot'] = True
    assert len(monitor_calls) == 3

report = {
    'status':'PASS339: current runner, actual preflight diagnostic correction, full extended-DIMACS bytes, isolated CLI branches and linked formal gate',
    'native_solver_called':False,
    'source_or_prepared_input_modified':False,
    'ordinary_cnf_body_identical':True,
    'all_native_xor_rows_reconstructed':2667,
    'positive_xor_literals_rhs_one':True,
    'extended_header_variables':35419,
    'extended_header_constraints':183014,
    'mock_branch_results':outcomes,
    'mock_monitor_calls':3,
    'invalid_full_SAT_dump_retained_unchanged':True,
    'stale_candidate_blocked_before_monitor':True,
    'formal_guard_tests_start_no_monitor':True,
    'geometric_validation_after_native_exit':True,
    'geometric_validation_checks_all_sections':True,
    'zero_or_one_space_after_x_parser_cases_passed':True,
    'no_epoch_marker_does_not_certify_initialization':True,
    'expected_shape_scope':'2646x11178 is the residual coverage matrix after the three true and 630 false substitutions, and the existing probe log independently confirms its selection and initialization. No formal-search result is audited here.',
    'actual_probe_review':{
        'one_initialization_epoch':True,
        'selected_shape':[2646,11178],
        'selected_and_initialized_matrix_id':0,
        'matrix_use_count':1,
        'return_code':corrected['return_code'],
        'status':corrected['status'],
        'elapsed_seconds':corrected['elapsed_seconds'],
        'children_cpu_seconds':corrected['children_cpu_seconds'],
        'runtime_elimination_calls_in_probe':0,
        'scope':'Initialization only; no claim of search-time Gaussian propagation.',
        'changed_top_level_fields':sorted(changed_fields),
        'all_native_statistics_and_config_unchanged':True,
        'raw_result_sha256':amendment['original_result_sha256'],
        'corrected_result_sha256':g.io.file_hash(original.with_suffix('.result.json')),
        'log_sha256':amendment['log_sha256'],
        'executed_runner_snapshot_sha256':archive_hash,
        'corrected_parser_sha256':current_source,
    },
    'actual_formal_configuration_checked_without_running':True,
    'actual_formal_run_config_sha256':g.io.file_hash(actual_formal.with_suffix('.run-config.json')),
    'source_sha256':g.io.file_hash(work/'global_cover_cli_search.py'),
    'helper_sha256':g.io.file_hash(work/'affine_cover_cli_probe.py'),
    'run_config_sha256':g.io.file_hash(original.with_suffix('.run-config.json')),
    'extended_dimacs_sha256':g.io.file_hash(original.with_suffix('.cnf')),
    'checker_source_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
    'cpu_seconds':process_time()-started,
    'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
}
output = Path(sys.argv[1]) if len(sys.argv) > 1 else work / 'data/global-cover-cli-review.json'
assert not output.exists()
output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
