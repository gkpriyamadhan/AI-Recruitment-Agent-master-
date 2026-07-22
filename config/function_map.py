from tools.parser import extract_text_from_pdf, extract_text_from_docx, read_text_from_file
from tools.keyword_matcher import match_keywords, evaluate_candidate_match
from tools.save_data import save_candidate_data

from autogen import register_function

def register_functions(agents):
    """
    Register functions for different agents using AutoGen function mapping.
    agents: dict containing agent instances with keys 'screening_assistant', 'data_manager', 'user_proxy'
    """
    function_map = {
        'screening_assistant': [
            {
                'function': extract_text_from_pdf,
                'description': "Extract text from a PDF resume.",
                'name': "extract_text_from_pdf"
            },
            {
                'function': read_text_from_file,
                'description': "Read text from a file.",
                'name': "read_text_from_file"
            },
            {
                'function': match_keywords,
                'description': "Match keywords in a resume against job requirements.",
                'name': "match_keywords"
            }
        ],
        'data_manager': [
            {
                'function': extract_text_from_pdf,
                'description': "Extract text from a PDF resume.",
                'name': "extract_text_from_pdf_data_manager"
            },
            {
                'function': save_candidate_data,
                'description': "Save candidate data to CSV file database.",
                'name': "save_candidate_data"
            },
            {
                'function': match_keywords,
                'description': "Match keywords in a text.",
                'name': "match_keywords"
            }
        ]
    }

    # Register functions for each agent
    for agent_name, functions in function_map.items():
        if agent_name in agents:
            for func_info in functions:
                try:
                    register_function(
                        func_info['function'],
                        caller=agents[agent_name],
                        executor=agents['user_proxy'],
                        description=func_info['description'],
                        name=func_info['name']
                    )
                except Exception as e:
                    print(f"Warning registering tool {func_info['name']} for {agent_name}: {e}")