import unittest
from unittest.mock import patch
from gd import llm
from gd.session import GDSession

class RoutingTests(unittest.TestCase):
    def test_distribution(self):
        for providers in [['openai','gemini','groq'], ['gemini'], []]:
            with patch.object(llm,'cloud_providers',return_value=providers):
                s=GDSession('AI','watch',3,participant_count=5,custom_personalities=['Critical thinker'])
                self.assertEqual([a['provider'] for a in s.agents], [providers[i%len(providers)] if providers else 'ollama' for i in range(5)])
                self.assertEqual(s.agents[0]['personality'],'Critical thinker')
    def test_full_flow(self):
        with patch.object(llm,'cloud_providers',return_value=[]), patch.object(llm,'installed_ollama_models',return_value=[]):
            for mode in ['watch','join']:
                for count in range(2,9):
                    s=GDSession('AI',mode,3,participant_count=count)
                    s.start()
                    for _ in range(50):
                        if s.phase=='done': break
                        if s.waiting_for_student(): s.student_turn('')
                        else: s.step()
                    self.assertEqual(s.phase,'done')
    def test_fallback(self):
        with patch.object(llm,'cloud_providers',return_value=['openai','gemini']), patch.object(llm,'installed_ollama_models',return_value=['gemma2:2b']), patch.object(llm.ProviderConfig,'get_provider_config',return_value={'model':'test'}), patch.object(llm,'chat',side_effect=[RuntimeError(),RuntimeError(),'Local answer.']) as chat:
            s=GDSession('AI','watch',3)
            t=s._agent_speaks('rohan','opening')
            self.assertEqual([c.args[0] for c in chat.call_args_list],['openai','gemini','ollama'])
            self.assertEqual(t['model'],'ollama: gemma2:2b')
if __name__=='__main__': unittest.main()
