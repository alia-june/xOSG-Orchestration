import json,sys,unittest
from pathlib import Path
class Result(unittest.TextTestResult):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw); self.passed=[]
    def addSuccess(self,t):
        super().addSuccess(t); self.passed.append(t.id())
if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2,resultclass=Result).run(unittest.defaultTestLoader.loadTestsFromNames(['test_navigator','hammer','expanded','race_baseline','race_tests','transaction_tests']))
    Path(sys.argv[1]).write_text(json.dumps({'count':r.testsRun,'passed':r.passed,'skipped':len(r.skipped),'errors':len(r.errors),'failures':len(r.failures)}))
    sys.exit(not r.wasSuccessful())
