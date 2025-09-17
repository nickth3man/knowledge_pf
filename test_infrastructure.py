"""Quick test script for infrastructure functionality."""

from src.dynamic_kb.utils import call_llm, search_web, fetch_source_content

print("✓ Imports work")

result = search_web('test', {'limit': '2'})
print(f"✓ Search works: {len(result)} results")

if result:
    doc = fetch_source_content(result[0])
    print(f"✓ Fetch works: {len(doc.get('text', ''))} chars")
else:
    doc = fetch_source_content({'url': 'test'})
    print(f"✓ Fetch works: {len(doc.get('text', ''))} chars")

response = call_llm('Hello')
print(f"✓ LLM works: {response[:50]}...")

print("All infrastructure tests passed!")
