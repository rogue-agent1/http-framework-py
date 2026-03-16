import socket,re,json
class Request:
    def __init__(self,method,path,headers,body=''):
        self.method=method; self.path=path; self.headers=headers; self.body=body
        self.params={}
    def json(self): return json.loads(self.body) if self.body else None
class Response:
    def __init__(self,status=200,body='',content_type='text/plain'):
        self.status=status; self.body=body; self.headers={'Content-Type':content_type}
    def to_bytes(self):
        status_text={200:'OK',201:'Created',400:'Bad Request',404:'Not Found',500:'Internal Server Error'}
        lines=[f"HTTP/1.1 {self.status} {status_text.get(self.status,'OK')}"]
        self.headers['Content-Length']=str(len(self.body.encode()))
        for k,v in self.headers.items(): lines.append(f"{k}: {v}")
        return ('\r\n'.join(lines)+'\r\n\r\n'+self.body).encode()
    @staticmethod
    def json_response(data,status=200):
        return Response(status,json.dumps(data),'application/json')
class App:
    def __init__(self): self.routes=[]; self.middleware=[]
    def route(self,method,pattern):
        def decorator(fn):
            parts=pattern.split('/')
            regex_parts=[]
            params=[]
            for p in parts:
                if p.startswith(':'): params.append(p[1:]); regex_parts.append('([^/]+)')
                else: regex_parts.append(re.escape(p))
            self.routes.append((method,re.compile('^'+'/'.join(regex_parts)+'$'),params,fn))
            return fn
        return decorator
    def get(self,pattern): return self.route('GET',pattern)
    def post(self,pattern): return self.route('POST',pattern)
    def handle(self,req):
        for method,regex,params,handler in self.routes:
            if method!=req.method: continue
            m=regex.match(req.path)
            if m: req.params=dict(zip(params,m.groups())); return handler(req)
        return Response(404,'Not Found')
if __name__=="__main__":
    app=App()
    @app.get('/users/:id')
    def get_user(req): return Response.json_response({'id':req.params['id'],'name':'Alice'})
    @app.post('/users')
    def create_user(req): return Response(201,'Created')
    req=Request('GET','/users/42',{})
    res=app.handle(req)
    assert res.status==200 and '"id": "42"' in res.body
    req2=Request('POST','/users',{})
    assert app.handle(req2).status==201
    assert app.handle(Request('GET','/nope',{})).status==404
    print(f"GET /users/42: {res.body}")
    print("All tests passed!")
