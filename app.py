"""Chat with a webpage using retrieval-augmented generation."""
import logging
import streamlit as st
import netchat
from netchat import load_page, answer_question

st.set_page_config(page_title='NetChat', page_icon='🐦')
st.title('NetChat 🐦')
st.caption('Load a webpage, then ask questions about its content.')

@st.cache_resource(show_spinner='Starting the language model…')
def get_model():
    return netchat.load_model()

with st.sidebar:
    st.header('About')
    st.caption('Free to use, with no token or account. Answers come from Qwen2.5 1.5B, a small model running on this '
               "app's own processor, so they can take a little while. Check them against the source passages.")
    if st.button('Clear conversation'):
        st.session_state.messages = []

with st.form('load_page'):
    url = st.text_input('Website URL', placeholder='https://example.com/article')
    submitted = st.form_submit_button('Load webpage')
if submitted:
    try:
        with st.spinner('Reading webpage…'):
            page = load_page(url)
        st.session_state.page = page
        st.session_state.messages = []
    except Exception as exc:
        st.error(f'Could not load this webpage: {exc}')
page = st.session_state.get('page')
if not page:
    st.info('Enter a public webpage URL to begin.')
else:
    st.success(f"Loaded: {page['title']}")
    st.caption(f"Active source: {page['url']}")
    with st.expander('Page preview'):
        st.write(page['text'][:3000])
    messages = st.session_state.setdefault('messages', [])
    for message in messages:
        with st.chat_message(message['role']):
            st.write(message['content'])
            if message.get('sources'):
                with st.expander('Source passages'):
                    for passage in message['sources']:
                        st.write(passage)
    question = st.chat_input('Ask about this webpage')
    if question:
        try:
            with st.chat_message('user'):
                st.write(question)
            with st.chat_message('assistant'), st.spinner('Reading the page…'):
                answer, passages = answer_question(page, question, messages, get_model(), on_text=st.empty().markdown)
            messages.extend([{'role': 'user', 'content': question}, {'role': 'assistant', 'content': answer, 'sources': passages}])
            st.rerun()
        except Exception as exc:
            logging.getLogger('netchat').error('Could not answer: %s: %s', type(exc).__name__, exc)
            st.error('Could not write an answer. Please try again.')
