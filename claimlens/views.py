import logging
from pathlib import Path
from uuid import uuid4
from django.http import FileResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_GET
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from .service import Workspace


def owner(request):
    if 'workspace_owner' not in request.session: request.session['workspace_owner']=str(uuid4())
    return request.session['workspace_owner']


@require_GET
@ensure_csrf_cookie
def index(request):
    owner(request)
    return FileResponse(open(Path(__file__).parent/'static'/'claimlens'/'index.html','rb'),content_type='text/html; charset=utf-8')


class StartInput(serializers.Serializer):
    claim_id=serializers.CharField(max_length=30)


class AskInput(StartInput):
    session_id=serializers.UUIDField()
    question=serializers.CharField(max_length=1000)


@method_decorator(csrf_protect,name='dispatch')
class DemoAPI(APIView):
    def run(self,fn):
        try: return Response(fn())
        except ValueError as exc: return Response({'error':str(exc)},status=400)
        except Exception:
            logging.getLogger(__name__).exception('Workspace request failed')
            return Response({'error':'Request could not be completed. Check the local configuration and logs.'},status=503)


class Claims(DemoAPI):
    def get(self,request):
        owner(request); return self.run(lambda:Workspace().queue())


class Detail(DemoAPI):
    def get(self,request,claim):
        owner(request); return self.run(lambda:Workspace().detail(claim))


class Sessions(DemoAPI):
    def post(self,request):
        form=StartInput(data=request.data); form.is_valid(raise_exception=True)
        return self.run(lambda:Workspace().start(owner(request),form.validated_data['claim_id']))


class Ask(DemoAPI):
    def post(self,request):
        form=AskInput(data=request.data); form.is_valid(raise_exception=True); d=form.validated_data
        return self.run(lambda:Workspace().ask(owner(request),str(d['session_id']),d['claim_id'],d['question']))


class Close(DemoAPI):
    def delete(self,request,sid): return self.run(lambda:Workspace().close(owner(request),str(sid)))
