import unittest
from types import SimpleNamespace
from unittest.mock import patch
from netchat import load_page, retrieve, answer_question, validate_url

PAGE = {'url': 'https://example.com', 'title': 'Example', 'text': 'Example content', 'chunks': ['The rocket launches in October from Florida.', 'The garden grows roses and tulips.']}

class FakeModel:
    """Stands in for the language model and records what it was sent."""
    def __init__(self, *pieces):
        self.pieces = pieces

    def create_chat_completion(self, **kwargs):
        self.sent = kwargs
        yield {'choices': [{'delta': {'role': 'assistant'}}]}
        for piece in self.pieces:
            yield {'choices': [{'delta': {'content': piece}}]}

class BackendTests(unittest.TestCase):
    def test_retrieval_and_followup(self):
        self.assertIn('rocket', retrieve(PAGE['chunks'], 'When does the rocket launch?', [])[0])
        self.assertIn('rocket', retrieve(PAGE['chunks'], 'Where?', [{'role': 'user', 'content': 'When does the rocket launch?'}])[0])

    def test_invalid_and_private_urls(self):
        for url in ['file:///etc/passwd', 'hello', 'http://127.0.0.1', 'http://[::1]']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate_url(url)

    def test_page_extraction(self):
        response = SimpleNamespace(is_redirect=False, headers={'Content-Type': 'text/html'}, raise_for_status=lambda: None,
            iter_content=lambda size: [b'<title>Rocket</title><nav>Noise</nav><main>The rocket launches in October from Florida. Tickets open in September.</main><script>bad()</script>'])
        with patch('netchat.validate_url'), patch('netchat.requests.get') as get:
            get.return_value.__enter__.return_value = response
            page = load_page('https://example.com')
        self.assertEqual(page['title'], 'Rocket')
        self.assertNotIn('Noise', page['text'])
        self.assertNotIn('bad()', page['text'])

    def test_answer_streams_and_uses_passages_and_history(self):
        model, shown = FakeModel('In ', 'October.'), []
        history = [{'role': 'user', 'content': 'Tell me about the rocket', 'sources': ['x']}]
        answer, sources = answer_question(PAGE, 'When?', history, model, on_text=shown.append)
        self.assertEqual(answer, 'In October.')
        self.assertEqual(shown, ['In ', 'In October.'])
        self.assertEqual(len(sources), 2)
        sent = model.sent['messages']
        self.assertIn('The rocket launches in October', sent[0]['content'])
        self.assertEqual(sent[1:], [{'role': 'user', 'content': 'Tell me about the rocket'}, {'role': 'user', 'content': 'When?'}])

    def test_opening_passage_is_always_included(self):
        # The introduction usually says who, what and when, even if it shares no words with the question.
        chunks = ['Vannevar Bush described the memex.'] + [f'The idea and concept, part {n}.' for n in range(5)] + ['Tickets cost ten dollars.']
        _, sources = answer_question(dict(PAGE, chunks=chunks), 'What do tickets cost?', [], FakeModel('Ten dollars.'))
        self.assertEqual(sources[0], chunks[0])
        self.assertIn(chunks[-1], sources)
        self.assertEqual(len(sources), 3)

    def test_empty_answer_fails(self):
        with self.assertRaises(ValueError):
            answer_question(PAGE, 'When?', [], FakeModel())

class AppTests(unittest.TestCase):
    def test_startup_and_page_switch(self):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file('app.py').run(timeout=30)
        self.assertEqual(len(at.exception), 0)
        with patch('netchat.load_page', return_value=PAGE):
            at.text_input[-1].set_value('https://example.com')
            next(b for b in at.button if b.label == 'Load webpage').click().run()
        self.assertEqual(at.session_state.page['title'], 'Example')
        at.session_state.messages = [{'role': 'user', 'content': 'Old question'}]
        newer = dict(PAGE, title='New page', url='https://example.org')
        with patch('netchat.load_page', return_value=newer):
            at.text_input[-1].set_value('https://example.org')
            next(b for b in at.button if b.label == 'Load webpage').click().run()
        self.assertEqual(at.session_state.page['title'], 'New page')
        self.assertEqual(at.session_state.messages, [])
        self.assertEqual(len(at.exception), 0)

    def test_model_failure_can_be_retried(self):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file('app.py')
        at.session_state.page = PAGE
        at.run(timeout=30)
        with patch('netchat.load_model'), patch('netchat.answer_question', side_effect=RuntimeError('provider failed')), self.assertLogs('netchat', 'ERROR') as logs:
            at.chat_input[0].set_value('When is launch?').run()
        self.assertIn('provider failed', logs.output[0])
        self.assertEqual(at.session_state.messages, [])
        self.assertEqual(len(at.error), 1)
        with patch('netchat.load_model'), patch('netchat.answer_question', return_value=('October [1]', PAGE['chunks'])):
            at.chat_input[0].set_value('When is launch?').run()
        self.assertEqual(at.session_state.messages[-1]['content'], 'October [1]')
        self.assertEqual(len(at.exception), 0)

    def test_needs_no_token_or_account(self):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file('app.py')
        at.session_state.page = PAGE
        with patch.dict('os.environ', clear=False) as env, patch('huggingface_hub.get_token', return_value=None):
            env.pop('HF_TOKEN', None)
            at.run(timeout=30)
        self.assertEqual([field.label for field in at.text_input], ['Website URL'])
        self.assertFalse(at.chat_input[0].disabled)

if __name__ == '__main__':
    unittest.main()
