"""Verify the Synaxis controller wire recipe reuses reviewed wire and brass ingredients."""
import json
from pathlib import Path
import unittest


RESOURCE = Path(__file__).resolve().parents[1] / 'resources/data/motiquies/recipe/synaxis_controller_wire.json'


class ControllerWireRecipeTest(unittest.TestCase):
    def test_uses_existing_wire_and_brass_technology(self):
        """Assert the shaped recipe keeps its result and exact ingredient counts."""
        self.assertTrue(RESOURCE.is_file(), 'Missing server recipe for the Synaxis controller wire')
        recipe = json.loads(RESOURCE.read_text(encoding='utf-8'))
        self.assertEqual(recipe['type'], 'minecraft:crafting_shaped')
        self.assertEqual(recipe['result'], {'id': 'synaxis:controller_wire_cable', 'count': 1})
        # Count pattern symbols by ingredient so unused or extra keys cannot slip through.
        counts = {
            ingredient['item']: sum(row.count(symbol) for row in recipe['pattern'])
            for symbol, ingredient in recipe['key'].items()
        }
        self.assertEqual(counts, {'drivebywire:wire': 1, 'create:electron_tube': 1, 'create:brass_sheet': 2})


if __name__ == '__main__':
    unittest.main()
