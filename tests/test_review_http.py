from io import BytesIO
from urllib.request import HTTPRedirectHandler

from gri_models.review import run


def test_firewall_header_is_origin_only(monkeypatch):
    requests = []

    def capture(req, timeout):
        requests.append(req)
        response = BytesIO()
        response.status = 200
        return response

    monkeypatch.setattr(run, '_secret', lambda *args: 'dummy')
    monkeypatch.setattr(run.urllib.request, 'urlopen', capture)
    external = 'https://globalrobotindex.com.example.org/file'
    run._http('GET', run.SITE + '/en')
    run._http('GET', external, headers={'X-Gri-Bypass': 'dummy'})
    run._http('GET', 'http://globalrobotindex.com/en')
    assert requests[0].get_header('X-gri-bypass') == 'dummy'
    redirect = HTTPRedirectHandler().redirect_request(requests[0], None, 302, '', {}, external)
    for req in [redirect, *requests[1:]]:
        assert not req.has_header('X-gri-bypass')
