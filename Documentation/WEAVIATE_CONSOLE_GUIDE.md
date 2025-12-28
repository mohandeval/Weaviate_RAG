# Weaviate Console User Guide - Local Docker Instance

# Reference Guide : https://docs.weaviate.io/weaviate/concepts 

Weaviate Academy : https://academy.weaviate.io/courses/wa050-py?__hstc=214173698.930b36f235a58186642778238c4c9f6f.1766422738164.1766422738164.1766612554665.2&__hssc=214173698.1.1766612554665&__hsfp=1532857360

## Learning Paths

https://academy.weaviate.io/paths 


## Quick Start Guide for http://localhost:3000



### ✅ Step 1: Access the Console
1. Open browser: `http://localhost:3000`
2. You'll see the Weaviate Console connection screen

### ✅ Step 2: Connect to Your Local Instance

**IMPORTANT**: The console at `localhost:3000` is just a web interface. You MUST manually connect it to your Weaviate instance.

#### Connection Steps:
1. **On the connection screen, enter:**
   ```
   Connection URL: http://localhost:8080
   ```
   
2. **Authentication:**
   - Select: **"No Authentication"** (since your docker-compose has anonymous access enabled)
   - Or leave authentication fields blank

3. **Click: "Connect"** button (usually pink/magenta colored)

4. **Wait for connection** - you should see a brief loading indicator

### ✅ Step 3: Navigate the Interface

Once connected, you'll see the main dashboard with these sections:

#### 📋 **HOME Tab** (Dashboard)
- Overview of your instance
- Cluster information
- Total objects count
- System status

#### 📁 **SCHEMA Tab** (Collections)
- Lists all your collections/classes
- Click on **"DocumentChunks"** to see:
  - Collection name
  - Properties (text, source)
  - Vector configuration
  - Total object count (should show 75)

#### 📦 **OBJECTS Tab** (Data Browser)
**This is where you view your actual chunks!**
1. Select collection: **"DocumentChunks"** from dropdown
2. You'll see a table/list of objects
3. Each row represents one chunk
4. Click any row to expand and see:
   - Full text content
   - Source file metadata
   - UUID
   - Vector (if expanded)

#### 🔍 **QUERY Tab** (GraphQL Explorer)
- Advanced querying interface
- Pre-filled with example queries
- Top toolbar has: Prettify, Copy, History, Schema, Share

**Example Query to View Your Chunks:**
```graphql
{
  Get {
    DocumentChunks(limit: 10) {
      text
      source
      _additional {
        id
        certainty
      }
    }
  }
}
```

Click the ▶️ Play button to execute

---

## 🔧 Troubleshooting

### Problem: "Cannot connect" or "Connection failed"

**Solution 1: Verify Weaviate is running**
```bash
docker ps | Select-String "weaviate"
```
Both containers should show "Up" status

**Solution 2: Test direct connection**
Open browser to: `http://localhost:8080/v1/.well-known/ready`
Should return: `true`

**Solution 3: Check the URL**
- Must use: `http://localhost:8080` (not port 3000!)
- Include `http://` prefix
- No trailing slash

### Problem: Console loads but shows no collections

**This means you're not connected!** 
- Look for connection status indicator (usually top-right)
- If disconnected, click "Connect" and re-enter `http://localhost:8080`

### Problem: See other tabs but no "Schema" or "Objects"

**You're in GraphQL-only view**
- Look for navigation menu (hamburger icon ☰ or sidebar)
- Click to switch views/tabs

---

## 🎯 Quick Validation Commands (Python)

### View all collections:
```python
import weaviate
client = weaviate.connect_to_local()
print(client.collections.list_all())
client.close()
```

### Count objects in DocumentChunks:
```python
import weaviate
client = weaviate.connect_to_local()
collection = client.collections.get("DocumentChunks")
count = collection.aggregate.over_all(total_count=True)
print(f"Total chunks: {count.total_count}")
client.close()
```

---

## 📚 Official Resources

- Weaviate Docs: https://weaviate.io/developers/weaviate
- REST API Reference: https://weaviate.io/developers/weaviate/api/rest
- GraphQL Reference: https://weaviate.io/developers/weaviate/api/graphql

---

## 🔗 Your Instance URLs

- **Console GUI**: http://localhost:3000
- **Weaviate API**: http://localhost:8080
- **REST Meta**: http://localhost:8080/v1/meta
- **Schema Endpoint**: http://localhost:8080/v1/schema
- **Objects Endpoint**: http://localhost:8080/v1/objects?class=DocumentChunks&limit=10
- **GraphQL Endpoint**: http://localhost:8080/v1/graphql
- **Health Check**: http://localhost:8080/v1/.well-known/ready

---

## ⚙️ Your Current Setup

```yaml
Collections:
  - DocumentChunks (75 objects) ✅
  - TestCollection (0 objects)
  - QuickStartDemo (0 objects)

Docker Containers:
  - weaviate (port 8080) - Main database
  - weaviate-console (port 3000) - Web UI
```

**Remember**: Port 3000 is just the web interface. You must connect it to port 8080 where your actual data lives!
