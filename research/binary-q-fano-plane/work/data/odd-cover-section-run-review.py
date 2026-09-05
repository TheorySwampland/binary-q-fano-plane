"""Isolated wrapper branches, with every process launch disabled."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
import importlib.util
import io
import json
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import process_time
from types import SimpleNamespace

resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
started = process_time()
work = Path('research/binary-q-fano-plane/work').resolve()
sys.path.insert(0, str(work))
sys.dont_write_bytecode = True

def forbidden(*args, **kwargs):
    raise AssertionError('No process launch is permitted in this audit')
subprocess.Popen = forbidden
spec = importlib.util.spec_from_file_location('reviewed_wrapper', work / 'odd_cover_section_run.py')
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
config = w.checked_config()
assert sha256(Path(w.__file__).read_bytes()).hexdigest() == '026048f7a8f037657b97ffb9f4dd7e6c6272832f9b1ffe97eda442e8ddab9065'
assert w.file_hash(w.CONFIG_PATH) == '31e0a2938999f05501b20ac3b30c045e53cc458c7d89c4f18335111f5dd344e1'
assert set(config['sources']) == set(w.source_paths())
assert all(Path(config['sources'][k]['path']) == p for k, p in w.source_paths().items())
assert all(Path(config['inputs'][suffix]['path']) == w.MODEL_PREFIX.with_suffix(suffix)
           for suffix in ('.cnf','.geometry.json','.counter.json','.encoding.json'))
assert config['reserved_outputs'] == [str(p) for p in w.reserved_outputs()]
assert not any(p.exists() for p in w.reserved_outputs())
actual_config_hash = w.file_hash(w.CONFIG_PATH)
actual_wrapper_hash = w.file_hash(Path(w.__file__))
checks = ['actual config binds every consumed source and input', 'exact CLI commands and budgets',
          'all current output paths absent', 'all binary and input hashes match']
original_checked = w.checked_config
original_stage = w.run_stage

def relocate(d):
    w.DATA = d
    w.MODEL_PREFIX = d / 'section'
    w.SOLVE_PREFIX = d / 'solve'
    w.CHECK_PREFIX = d / 'check'
    w.CONFIG_PATH = d / 'config.json'
    w.CLAIM_PATH = d / 'claim.json'
    w.RESULT_PATH = d / 'result.json'
    w.MODEL_PATH = d / 'solve.model'
    w.PROOF_PATH = d / 'solve.drat'
    w.CONFIG_PATH.write_text('{}')

with TemporaryDirectory(prefix='odd-section-wrapper-review-') as temp:
    root = Path(temp)
    relocate(root)
    old = (w.runtime.base.MEMORY_LIMIT, w.runtime.base.MEMORY_STOP, w.runtime.process_memory)
    fake_usage = [{'pid':1, 'rss_bytes':1234, 'cpu_percent':0.0}]
    w.runtime.process_memory = lambda pids: fake_usage
    stable_sampler = w.runtime.process_memory
    def fake_monitor(command, prefix, native, outer):
        assert (native,outer) == (10,15)
        assert (w.runtime.base.MEMORY_LIMIT,w.runtime.base.MEMORY_STOP) == (300_000_000,285_000_000)
        prefix.with_suffix('.log').write_text('s UNKNOWN\n')
        state = {'solver_process_reaped':True, 'return_code':0, 'stop_reason':None}
        try:
            w.runtime.process_memory([1])
        except w.ProofSizeStop:
            state['stop_reason'] = 'supervisor_exception'
            prefix.with_suffix('.heartbeat.json').write_text(json.dumps(state))
            raise
        return state
    w.cli_monitor.run_monitored_cli = fake_monitor
    w.PROOF_PATH.write_bytes(b'x')
    normal = original_stage(['fake'], root/'normal', watch_proof=True)
    assert normal['stop_reason'] is None and normal['shared_memory_constants_and_sampler_restored']
    with w.PROOF_PATH.open('wb') as stream:
        stream.truncate(w.PROOF_STOP)
    capped = original_stage(['fake'], root/'cap', watch_proof=True)
    assert capped['stop_reason'] == 'proof_size_limit' and capped['proof_limit_triggered']
    assert capped['solver_process_reaped'] and capped['raw_monitor_stop_reason'] == 'supervisor_exception'
    assert capped['largest_sampled_proof_bytes'] == 50_000_000
    assert w.runtime.process_memory is stable_sampler
    assert (w.runtime.base.MEMORY_LIMIT,w.runtime.base.MEMORY_STOP) == old[:2]
    checks += ['normal stage restores sampler and memory constants', 'proof threshold exception preserves reap evidence and restores shared state']
    w.runtime.process_memory = old[2]

    outcomes = []
    cases = [(0,None,None,None,'',False),
             (20,'memory_limit',None,None,'',False),
             (20,None,0,None,'s VERIFIED\n',True),
             (20,None,0,None,'s NOT VERIFIED\n',False),
             (20,None,1,None,'s VERIFIED\n',False),
             (20,None,0,'external_wall_limit','s VERIFIED\n',False),
             (20,None,0,None,'s VERIFIED but extra text\n',False)]
    for index,(solver_rc,solver_stop,checker_rc,checker_stop,checker_log,expected) in enumerate(cases):
        d = root / f'case{index}'
        d.mkdir()
        relocate(d)
        w.checked_config = lambda: {'scope':'local section only','solver_command':['fake-solve'],'checker_command':['fake-check']}
        calls = []
        def stage(command, prefix, **kwargs):
            calls.append(command)
            assert w.CLAIM_PATH.exists()
            if command == ['fake-solve']:
                w.PROOF_PATH.write_bytes(b'fake-proof')
                return {'return_code':solver_rc,'stop_reason':solver_stop}
            assert len(calls) == 2 and solver_rc == 20 and solver_stop is None
            prefix.with_suffix('.log').write_text(checker_log)
            return {'return_code':checker_rc,'stop_reason':checker_stop}
        w.run_stage = stage
        with redirect_stdout(io.StringIO()):
            w.run()
        result = json.loads(w.RESULT_PATH.read_text())
        assert result['local_nonexistence_certified'] is expected
        assert result['complete_global_design_verified'] is False
        assert result['solver_invocations'] == 1
        assert result['checker_invocations'] == (checker_rc is not None)
        before = len(calls)
        try:
            w.run()
        except FileExistsError:
            pass
        else:
            raise AssertionError('Repeated solve was not rejected')
        assert len(calls) == before
        outcomes.append({'solver_rc':solver_rc,'solver_stop':solver_stop,'checker_rc':checker_rc,
                         'checker_stop':checker_stop,'checker_log':checker_log,'certified':expected})
    checks += ['seven UNKNOWN and UNSAT outcome cases', 'second invocation always rejected before fake stage']

    d = root / 'invalid-sat'
    d.mkdir()
    relocate(d)
    def invalid_stage(command, prefix, **kwargs):
        w.MODEL_PATH.write_text('s SATISFIABLE\nv -1 0\n')
        return {'return_code':10,'stop_reason':None}
    w.run_stage = invalid_stage
    actual_generator = w.load_generator()
    def verify_original(path, prefix):
        actual_generator.verify_model(path, work / 'data/odd-cover-section')
    w.load_generator = lambda: SimpleNamespace(verify_model=verify_original)
    with redirect_stdout(io.StringIO()):
        w.run()
    bad = json.loads(w.RESULT_PATH.read_text())
    assert 'verification failed' in bad['status']
    assert w.MODEL_PATH.read_text() == 's SATISFIABLE\nv -1 0\n'
    assert not w.MODEL_PREFIX.with_suffix('.candidate.json').exists()
    assert not (work/'data/odd-cover-section.candidate.json').exists()
    checks += ['invalid SAT rejected by actual original-CNF verifier; raw model retained']

report = {'status':'PASS: prepared wrapper and isolated result branches; no solver run',
          'wrapper_sha256':actual_wrapper_hash, 'config_sha256':actual_config_hash,
          'checks':checks, 'outcome_fixture':outcomes,
          'native_processes_launched':0, 'cpu_seconds':process_time()-started,
          'checker_source_sha256':sha256(Path(__file__).read_bytes()).hexdigest()}
output = Path(sys.argv[1])
assert not output.exists()
output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
