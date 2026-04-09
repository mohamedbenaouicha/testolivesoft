import asyncio, websockets
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIwY2U3OTRkYi1mMDcyLTRiMTAtOTZiMS1mYzk0NjQwMzk5NDIiLCJleHAiOjE3NzQzNTgzMTN9.6iZXzPE13-rnUMRtWQgsigMknGWLlB5OU98Dx4y4UCk"
USER_ID = "0ce794db-f072-4b10-96b1-fc9464039942"
URL = f"ws://127.0.0.1:8002/alerts/ws?user_id={USER_ID}&token={TOKEN}"

async def main():
    async with websockets.connect(URL) as ws:
        print("connected")
        while True:
            print(await ws.recv())

asyncio.run(main())
