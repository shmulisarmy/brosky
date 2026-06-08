


import subprocess
context_pieces = {

}

def clear_out_context_piece():
    pass



def create_context_piece(name: str, content: str):
    context_pieces[name] = content


def replace_context_piece(name: str, content: str):
    context_pieces[name] = content

codex_tmux_session = "codex"



def replace_recent_message_command(new_message: str):
    """
    Returns a tmux command to replace the most recent message in the codex session.
    """
    return f"""
tmux send-keys -t {codex_tmux_session} C-u
sleep 0.05
tmux send-keys -t {codex_tmux_session} -H 1b
sleep 0.05
tmux send-keys -t {codex_tmux_session} -H 1b
tmux send-keys -t {codex_tmux_session} Enter
tmux send-keys -t {codex_tmux_session} -l "{make_working_context()}"
tmux send-keys -t {codex_tmux_session} Enter
"""


def at_end_of_turn():
    print(replace_recent_message_command(make_working_context()))
    
    


def make_working_context():
    return """<working_context>
    """.join([f"<{name}>\n{content}\n</{name}>" for name, content in context_pieces.items()]) + "\n</working_context>"






