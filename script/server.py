import asyncio
import aiocoap.resource as resource
import aiocoap

class MotionResource(resource.Resource):
	async def render_put(self, request):
			payload= request.payload.decode('utf-8')
			print(f"\n>>>[CoAP Received] Data Masuk: {payload}", flush=True)
			return aiocoap.Message(code=aiocoap.CHANGED, payload=b"OK")

async def main(): 
	root = resource.Site()
	root.add_resource(['motion'], MotionResource())

	await aiocoap.Context.create_server_context(root, bind=('0.0.0.0', 5683))
	print("CoAP server running on port 5683...")
	await asyncio.Future()

if __name__== '__main__':
   asyncio.run(main())
