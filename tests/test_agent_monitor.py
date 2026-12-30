import unittest

from agent_monitor.db import Opportunity, OpportunityStore
from agent_monitor.monitor import save_new_opportunities
from agent_monitor.proposals import build_prompt, local_proposal


class OpportunityStoreTest(unittest.TestCase):
    def test_deduplicates_by_title_and_url(self) -> None:
        store = OpportunityStore()
        item = Opportunity("Estágio Python", "https://example.com/vaga", "Remoto")
        self.assertTrue(store.add(item))
        self.assertFalse(store.add(item))
        self.assertEqual(len(store.list()), 1)
        store.close()

    def test_save_only_new_items(self) -> None:
        store = OpportunityStore()
        first = Opportunity("Vaga A", "https://example.com/a")
        second = Opportunity("Vaga B", "https://example.com/b")
        self.assertEqual(save_new_opportunities(store, [first, second]), [first, second])
        self.assertEqual(save_new_opportunities(store, [first]), [])
        store.close()


class ProposalTest(unittest.TestCase):
    def test_prompt_forbids_invented_experience(self) -> None:
        prompt = build_prompt(
            Opportunity("Projeto Python", "https://example.com", "Automação"),
            "Estudante de Engenharia de Computação com Python e Playwright.",
        )
        self.assertIn("Não invente experiência", prompt)
        self.assertIn("Projeto Python", prompt)

    def test_local_proposal_is_reviewable_draft(self) -> None:
        draft = local_proposal(
            Opportunity("Projeto Python", "https://example.com"),
            "experiência com Python e automação.",
        )
        self.assertIn("Projeto Python", draft)
        self.assertIn("alinhar escopo", draft)


if __name__ == "__main__":
    unittest.main()
