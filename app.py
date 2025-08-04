import chainlit as cl
from qa_core import answer

@cl.on_message
async def _(msg: cl.Message):
    await cl.Message(content="🔍  Querying SEC...").send()
    reply = answer(msg.content)
    await cl.Message(content=reply).send()
