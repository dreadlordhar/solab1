import unittest
from algorithms import schedule, allocate, pages

class Tests(unittest.TestCase):
    def test_cpu(self):
        p=[('P1',0,8,2),('P2',1,4,1),('P3',2,2,3),('P4',3,5,2)]
        for alg in ['FCFS','SJF','SRTF','Round Robin','Priority']:
            timeline, rows=schedule(p,alg,2)
            self.assertEqual(sum(b-a for _,a,b in timeline),19)
            self.assertTrue(all(r[6]>=0 for r in rows))
        self.assertEqual([r[4] for r in schedule(p,'FCFS')[1]],[8,12,14,19])
        self.assertEqual([r[4] for r in schedule(p,'SRTF')[1]],[19,7,4,12])
    def test_idle(self):
        self.assertEqual(schedule([('P',3,2,1)],'FCFS')[0],[('IDLE',0,3),('P',3,5)])
    def test_memory(self):
        for alg in ['First Fit','Next Fit','Best Fit','Worst Fit']:
            rows,left=allocate([32,40,65,26,6,18,20,32],[15,30,5,10,20],alg)
            self.assertEqual(sum(left),159)
            self.assertTrue(all(r[2] is not None for r in rows))
        self.assertIsNone(allocate([2,3],[6],'First Fit')[0][0][2])
    def test_pages(self):
        refs=[(x,False) for x in [7,0,1,2,0,3,0,4,2,3,0,3,2]]
        self.assertEqual(pages(refs,3,'FIFO')[1],10)
        self.assertEqual(pages(refs,3,'LRU')[1],9)
        for alg in ['FIFO','LRU','NRU','Second Chance']:
            rows,faults,writes=pages(refs,3,alg)
            self.assertTrue(all(len(r[4])<=3 for r in rows))
            self.assertEqual(writes,0)

if __name__=='__main__':unittest.main()
