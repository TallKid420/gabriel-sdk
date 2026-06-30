"""Resource-oriented API namespaces for the Gabriel SDK.

Each Core domain (resources, agents, documents, memory, events, health) has a
synchronous and an asynchronous namespace class. They are thin: they build a
request spec, delegate transport to the owning client, and parse the response
into a typed model.
"""
