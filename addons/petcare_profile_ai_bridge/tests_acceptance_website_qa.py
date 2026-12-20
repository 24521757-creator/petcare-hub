"""Bounded question tests; run with Odoo shell and no real API calls."""
import json
from types import SimpleNamespace
from unittest.mock import patch

import requests
from odoo.addons.petcare_profile_ai_bridge.controllers import website_assistant as module


def run():
    assert module.WebsiteAssistant._question_intent('Mua đồ chơi cho chó 3 tuổi') == ('dog', 'toys')
    assert module.WebsiteAssistant._question_intent('Gợi ý thức ăn cho mèo') == ('cat', 'food')
    assert module.WebsiteAssistant._question_intent('Mèo cần ăn gì?') == ('cat', None)
    assert module.WebsiteAssistant._question_intent('Chó và mèo chơi gì?')[0] is None
    assert module.WebsiteAssistant._question_scope('Thời tiết hôm nay thế nào?') == 'unclear'
    assert module.WebsiteAssistant._question_scope('Tìm đồ chơi cho mèo') == 'relevant'
    assert module.WebsiteAssistant._question_scope('Thùi ăn gì?', 'Thùi') == 'relevant'
    assert module.WebsiteAssistant._question_scope('Mèo của tôi, email test@example.invalid') == 'sensitive'
    assert module.WebsiteAssistant._question_scope('Gọi số 0901234567') == 'sensitive'
    product = SimpleNamespace(id=123, name='fixture product', pc_ai_source_url='https://example.invalid')
    wizard = SimpleNamespace(
        pet_id=SimpleNamespace(species='cat', weight=4, pc_ai_coat='long'),
        product_ids=[],
        _verified_sentences=lambda item: ['fact one', 'fact two', 'fact three'],
        _validate_advice=lambda text, products: 'validated fixture answer',
        _api_config=lambda: {'provider': 'gemini', 'key': 'fixture-key', 'model': 'gemini-test'},
    )
    class Response:
        status_code = 200

        def __enter__(self): return self
        def __exit__(self, *args): pass
        def raise_for_status(self): pass
        def iter_content(self, size):
            yield json.dumps({'candidates': [{'finishReason': 'STOP', 'content': {
                'parts': [{'text': 'fixture answer'}]}}]}).encode()

    results = ['question_species_and_category_intent', 'scope_and_sensitive_screening']
    with patch.object(module, '_', lambda value: value), patch.object(
            module, 'request', SimpleNamespace(session={})), patch.object(
            module.requests, 'post', return_value=Response()) as post:
        ok, text = module.WebsiteAssistant()._answer_question(wizard, 'fixture question')
        assert ok and text == 'fixture answer'
        sent = json.loads(post.call_args.kwargs['json']['contents'][0]['parts'][0]['text'])
        assert set(sent) == {'species', 'weight_kg', 'coat', 'question'}
        results.append('answer_and_minimal_context')
        ok, _ = module.WebsiteAssistant()._answer_question(wizard, 'again')
        assert not ok and post.call_count == 1
        results.append('session_rate_limit')
    with patch.object(module, '_', lambda value: value), patch.object(
            module, 'request', SimpleNamespace(session={})), patch.object(
            module.requests, 'post', side_effect=requests.Timeout()):
        ok, text = module.WebsiteAssistant()._answer_question(wizard, 'fixture question')
        assert not ok and text
        results.append('timeout_fallback')
    wizard._api_config = lambda: {'provider': 'gemini', 'key': '', 'model': 'gemini-test'}
    with patch.object(module, '_', lambda value: value), patch.object(
            module.requests, 'post') as post:
        ok, text = module.WebsiteAssistant()._answer_question(wizard, 'fixture question')
        assert not ok and text and not post.called
        results.append('missing_key_no_http')
    return results
