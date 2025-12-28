"""Validate Weaviate vector store contents"""
import weaviate

# Connect to local Weaviate instance
client = weaviate.connect_to_local(host="localhost", port=8080)

try:
    print("=" * 60)
    print("WEAVIATE VECTOR STORE VALIDATION")
    print("=" * 60)

    # Get all collections (schemas)
    collections = client.collections.list_all()
    print(f"\n📚 Available Collections: {len(collections)}")

    for collection_name in collections:
        print(f"\n{'='*60}")
        print(f"Collection: {collection_name}")
        print(f"{'='*60}")

        collection = client.collections.get(collection_name)

        # Get aggregate count
        result = collection.aggregate.over_all(total_count=True)
        count = result.total_count
        print(
            f"  📊  collection_name = {collection_name} : Total Objects: {count}")

        if count is not None and count > 0:
            # Fetch sample objects
            response = collection.query.fetch_objects(limit=3)

            print(f"\n  🔍 Sample Objects (showing up to 3):")
            for i, obj in enumerate(response.objects, 1):
                print(f"\n  --- Object {i} ---")
                print(f"  UUID: {obj.uuid}")

                # Display properties
                for key, value in obj.properties.items():
                    if isinstance(value, str) and len(value) > 100:
                        print(f"  {key}: {value[:100]}...")
                    else:
                        print(f"  {key}: {value}")

                # Check if vectors exist
                if hasattr(obj, 'vector') and obj.vector:
                    if isinstance(obj.vector.get('default'), list):
                        print(
                            f"  ✅ Vector: Present (dimension: {len(obj.vector['default'])})")
                    else:
                        print(f"  ✅ Vector: Present")
        else:
            print("  ⚠️  Collection is empty!")

    print("\n" + "=" * 60)
    print("✅ Validation Complete")
    print("=" * 60)

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    client.close()
