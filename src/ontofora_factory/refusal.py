"""The error of what a person has to put right."""


class RefusedError(Exception):
    """Factory cannot go on until a person does something. The message says why, and what.

    Before a session starts, it ends the command: the ticket and the remote are as they were.
    """
