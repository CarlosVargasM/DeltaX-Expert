import unittest
from expert.meeting import identify_requests
class RequestTests(unittest.TestCase):
    def test_grounded(self):
        turns=[{"speaker":"Ana","text":"Calcula el total"}]
        items=[{"turn_id":0,"request":"Total","kind":"calculation","evidence":"Calcula el total"},{"turn_id":0,"request":"Otro","kind":"document","evidence":"inventado"}]
        self.assertEqual(len(identify_requests(turns,lambda *a:items)),1)
    def test_invalid(self):
        with self.assertRaises(ValueError): identify_requests([],lambda *a:{})
