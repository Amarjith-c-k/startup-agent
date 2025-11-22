import unittest
import sys
import os
import tempfile
import shutil

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.tools.compute_tool import ComputeTool
from src.tools.export_tool import ExportTool
from src.tools.search_tool import SearchTool


class TestComputeTool(unittest.TestCase):

    def setUp(self):
        self.compute_tool = ComputeTool()

    def test_calculate_unit_economics(self):
        result = self.compute_tool.calculate_unit_economics(
            cac=100,
            ltv=500,
            churn_rate=0.05,
            gross_margin=0.8
        )
        
        self.assertIn("ltv_cac_ratio", result)
        self.assertIn("payback_period_months", result)
        self.assertEqual(result["ltv_cac_ratio"], 5.0)

    def test_project_revenue(self):
        result = self.compute_tool.project_revenue(
            initial_customers=100,
            growth_rate=0.1,
            arpu=50,
            months=12
        )
        
        self.assertIn("projections", result)
        self.assertIn("total_revenue", result)
        self.assertEqual(len(result["projections"]), 12)


class TestExportTool(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.export_tool = ExportTool()

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_export_json(self):
        data = {"test": "data", "number": 42}
        filepath = os.path.join(self.temp_dir, "test.json")
        
        result_path = self.export_tool.export_json(data, filepath)
        
        self.assertEqual(result_path, filepath)
        self.assertTrue(os.path.exists(filepath))

    def test_export_markdown(self):
        content = "# Test\n\nThis is a test."
        filepath = os.path.join(self.temp_dir, "test.md")
        
        result_path = self.export_tool.export_markdown(content, filepath)
        
        self.assertEqual(result_path, filepath)
        self.assertTrue(os.path.exists(filepath))


class TestSearchTool(unittest.TestCase):

    def setUp(self):
        self.search_tool = SearchTool()

    def test_search(self):
        results = self.search_tool.search("test query")
        
        self.assertIsInstance(results, list)
        # Placeholder implementation returns empty list or mock data


if __name__ == '__main__':
    unittest.main()

