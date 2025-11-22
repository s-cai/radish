# Radish

A toy repo to replicate some functionalities of Redis, in order to learn system design principles.

## Setup

Create and activate the virtual environment:

```bash
uv venv
source .venv/bin/activate
```

Install dependencies:

```bash
uv pip install -e .
```

## Running the Server

Start the HTTP server:

```bash
python -m radish.server
```

The server will run on `http://localhost:5000`.

## API Endpoints

### GET - Retrieve a value
```bash
curl "http://localhost:5000/?key=mykey"
```

### POST - Set a key-value pair
```bash
curl -X POST http://localhost:5000/ \
  -H "Content-Type: application/json" \
  -d '{"key": "mykey", "value": "myvalue"}'
```

Set with TTL (time-to-live in seconds):
```bash
curl -X POST http://localhost:5000/ \
  -H "Content-Type: application/json" \
  -d '{"key": "mykey", "value": "myvalue", "ttl": 60}'
```

### GET /ttl - Get time-to-live for a key
```bash
curl "http://localhost:5000/ttl?key=mykey"
```

Returns:
- `-2` if key doesn't exist
- `-1` if key exists but has no expiry set
- Remaining TTL in seconds (>= 0) if expiry is set

### DELETE - Remove a key-value pair
```bash
curl -X DELETE "http://localhost:5000/?key=mykey"
```

## Development

Add this section as your project grows.

