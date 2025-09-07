from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import discord, asyncio

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

bots = {}

client = discord.Client()

@app.get('/api')
async def index():
    try:
        return JSONResponse(
            content={
                'success': True,
                'data': {
                    'routes': [r.path for r in app.routes]
                }
            },
            status_code=200
        )
    except Exception as err:
        return JSONResponse(
            content={
                'success': False,
                'data': {
                    'message': str(err)
                }
            },
            status_code=500
        )

class LoginReq(BaseModel):
    token: str
    presence: str=None
    text: str=None
    type: str=None

@app.post('/login')
async def login(req: LoginReq):
    if not req.presence or not req.presence == 'online' and not req.presence == 'idle' and not req.presence == 'dnd' and not req.presence == 'offline':
        presence = 'online'
    if req.token in bots:
        bot = bots[req.token]
        try:
            activity = discord.Activity(type=getattr(discord.ActivityType, activity_type), name=text)
            await bot.change_presence(status=discord.Status[presence], activity=activity)
            return JSONResponse(
                content={
                    'success': True
                },
                status_code=200
            )
        except Exception as e:
            return JSONResponse(
                content={
                    'success': False,
                    'message': str(e)
                },
                status_code=500
            )
    try:
        client = discord.Client()
        @client.event
        async def on_ready():
            activity = discord.Activity(type=getattr(discord.ActivityType, activity_type), name=text)
            await client.change_presence(status=discord.Status[presence], activity=activity)
        clients[token] = client
        await client.start(req.token)
        return JSONResponse(
            content={
                'success': True,
                'message': 'Discord Bot logged in and status updated successfully.'
            },
            status_code=200
        )
    except Exception as err:
        return JSONResponse(
            content={
                'success': False,
                'data': {
                    'message': str(err)
                }
            },
            status_code=500
        )

class LogoutReq(BaseModel):
    token: str

@app.post('/logout')
async def logout(req: LogoutReq):
    if req.token not in bots:
        return JSONResponse(
            content={
                'success': False,
                'message': 'Token is not logged in.'
            },
            status_code=400
        )
    try:
        bot = bots.pop(req.token)
        await bot.close()
        return JSONResponse(
            content={
                'success': True
            },
            status_code=200
        )
    except Exception as err:
        return JSONResponse(
            content={
                'success': False,
                'data': {
                    'message': str(err)
                }
            },
            status_code=500
        )

@client.event
async def on_ready():
    print(f'Logged in as {client.user}.')
