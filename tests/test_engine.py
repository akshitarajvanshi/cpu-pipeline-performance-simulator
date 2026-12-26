import csv, io, pathlib, subprocess, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
def run(code, mode='on'):
    r=subprocess.run([str(ROOT/'engine'),mode],input=code,text=True,capture_output=True,check=True)
    return list(csv.DictReader(io.StringIO(r.stdout)))
class PipelineTests(unittest.TestCase):
    def test_independent(self):
        self.assertEqual(run('ADD R1,R2,R3\nSUB R4,R5,R6')[-1]['WB'],'6')
    def test_forwarding(self):
        self.assertEqual(run('ADD R1,R2,R3\nSUB R4,R1,R5')[-1]['stalls'],'0')
    def test_no_forwarding(self):
        self.assertEqual(run('ADD R1,R2,R3\nSUB R4,R1,R5','off')[-1]['WB'],'8')
    def test_load_use(self):
        self.assertEqual(run('LOAD R1,R2\nADD R3,R1,R4')[-1]['stalls'],'1')
    def test_latest_writer(self):
        self.assertEqual(run('LOAD R1,R2\nADD R1,R3,R4\nADD R5,R1,R6')[-1]['stalls'],'0')
    def test_invalid(self):
        with self.assertRaises(subprocess.CalledProcessError): run('ADD R99,R1,R2')
if __name__=='__main__': unittest.main()
