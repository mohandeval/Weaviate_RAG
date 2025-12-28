"""Quick check of collections via REST API"""
import requests
import json

# Check Weaviate schema
print("=" * 60)
print("Checking Weaviate Collections via REST API")
print("=" * 60)

try:
    # Get schema
    response = requests.get("http://localhost:8080/v1/schema")

    if response.status_code == 200:
        schema = response.json()
        classes = schema.get('classes', [])

        print(f"\n✅ Connected! Found {len(classes)} collections:\n")

        for cls in classes:
            name = cls.get('class')
            properties = cls.get('properties', [])
            print(f"📁 Collection: {name}")
            print(f"   Properties: {len(properties)}")
            for prop in properties:
                print(f"     - {prop.get('name')} ({prop.get('dataType')})")

            # Get object count
            count_response = requests.get(
                f"http://localhost:8080/v1/objects?class={name}&limit=1"
            )
            if count_response.status_code == 200:
                count_data = count_response.json()
                total = count_data.get('totalResults', 'unknown')
                print(f"   Total Objects: {total}\n")
    else:
        print(f"❌ Failed to connect: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
