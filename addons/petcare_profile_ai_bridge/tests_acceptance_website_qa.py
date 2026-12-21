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
    assert module.WebsiteAssistant._question_intent('Mèo hay cào sofa, nên làm gì?') == ('cat', None)
    assert module.WebsiteAssistant._question_intent('Mèo hay cào sofa, đồ chơi có giúp không?') == ('cat', None)
    assert module.WebsiteAssistant._question_intent('Chó và mèo chơi gì?')[0] is None
    assert module.WebsiteAssistant._question_scope('Thời tiết hôm nay thế nào?') == 'unclear'
    assert module.WebsiteAssistant._question_scope('Tìm đồ chơi cho mèo') == 'relevant'
    assert module.WebsiteAssistant._question_scope('lược chải lông đi bạn') == 'relevant'
    assert module.WebsiteAssistant._question_scope('Thùi ăn gì?', 'Thùi') == 'relevant'
    assert module.WebsiteAssistant._question_scope('Mèo của tôi, email test@example.invalid') == 'sensitive'
    assert module.WebsiteAssistant._question_scope('Gọi số 0901234567') == 'sensitive'
    assert module.WebsiteAssistant._question_scope('Nếu bé vẫn cào thì sao?', has_context=True) == 'relevant'
    assert module.WebsiteAssistant._question_scope('Thời tiết hôm nay?', has_context=True) == 'unclear'
    controller = module.WebsiteAssistant()
    assert controller._catalog_topic('Mèo cào sofa thì làm sao?', None, []) == ('cat', 'toys', True)
    assert controller._catalog_topic('Mèo bỏ ăn, nên mua thức ăn nào?', None, []) == ('cat', None, False)
    assert controller._catalog_topic('Còn hàng không?', None, [
        {'catalog_topic': ['cat', 'toys', True]},
    ]) == ('cat', 'toys', True)
    assert controller._catalog_topic('Có loại dưới 300.000đ không?', None, [
        {'catalog_topic': ['cat', 'toys', True]}, {'catalog_topic': None},
    ]) == ('cat', 'toys', True)
    assert controller._catalog_topic('Có đồ chơi cho chó không?', None, []) == ('dog', 'toys', False)
    assert controller._product_reference('Món thứ hai còn hàng không?', [51, 24, 56]) == 24
    assert controller._product_reference('Món thứ 4 còn hàng không?', [51, 24, 56]) is False
    assert controller._product_reference('Món thứ hai còn hàng không?', []) is False
    assert controller._budget_limit('Có loại dưới 300.000đ không?') == (300000, False)
    assert controller._budget_limit('Tối đa 300k') == (300000, True)
    assert controller._scratch_preference('Miu thích bàn cào ngang.') == 'horizontal'
    assert controller._scratch_preference('Miu không thích bàn cào ngang.') is None
    assert controller._scratch_preference('Miu có thích cào đứng không?') is None
    wizard = SimpleNamespace(
        pet_id=SimpleNamespace(species='cat', weight=4, pc_ai_coat='long', birth_date=False,
                               pc_ai_scratch_preference=False),
        product_ids=[],
        _verified_sentences=lambda item: ['fact one', 'fact two', 'fact three'],
        _validate_advice=lambda text, products: 'validated fixture answer',
        _api_config=lambda: {'provider': 'gemini', 'key': 'fixture-key', 'model': 'gemini-test'},
    )
    class Response:
        status_code = 200

        def __init__(self, answer='fixture answer'):
            self.answer = answer

        def __enter__(self): return self
        def __exit__(self, *args): pass
        def raise_for_status(self): pass
        def iter_content(self, size):
            yield json.dumps({'candidates': [{'finishReason': 'STOP', 'content': {
                'parts': [{'text': self.answer}]}}]}).encode()

    results = ['question_species_and_category_intent', 'scope_and_sensitive_screening']
    with patch.object(module, '_', lambda value: value), patch.object(
            module, 'request', SimpleNamespace(session={})), patch.object(
            module.requests, 'post', return_value=Response()) as post:
        ok, text, ids = controller._answer_question(wizard, 'fixture question')
        assert ok and text == 'fixture answer'
        assert ids is None
        sent = json.loads(post.call_args.kwargs['json']['contents'][0]['parts'][0]['text'])
        assert set(sent) == {'species', 'weight_kg', 'coat', 'question'}
        prompt = post.call_args.kwargs['json']['systemInstruction']['parts'][0]['text']
        assert 'câu hỏi chăm sóc hoặc hành vi' in prompt
        results.append('answer_and_minimal_context')
        ok, _, _ = controller._answer_question(wizard, 'again')
        assert not ok and post.call_count == 1
        results.append('session_rate_limit')
    with patch.object(module, '_', lambda value: value), patch.object(
            module, 'request', SimpleNamespace(session={})), patch.object(
            module.requests, 'post', side_effect=requests.Timeout()):
        ok, text, _ = controller._answer_question(wizard, 'fixture question')
        assert not ok and text
        results.append('timeout_fallback')
    catalog_reply = Response(json.dumps({'answer': 'Thử đặt trụ cạnh ghế.', 'product_ids': [56, 999, 56]}))
    with patch.object(module, '_', lambda value: value), patch.object(
            module, 'request', SimpleNamespace(session={})), patch.object(
            module.requests, 'post', return_value=catalog_reply):
        ok, answer, ids = controller._answer_question(
            wizard, 'Mèo cào sofa thì làm sao?', catalog=[{'id': 56, 'availability': 'available'}])
        assert ok and answer == 'Thử đặt trụ cạnh ghế.' and ids == [56]
        results.append('catalog_reply_is_limited_to_published_candidates')
    wizard.pet_id.pc_ai_scratch_preference = 'horizontal'
    with patch.object(module, '_', lambda value: value), patch.object(
            module, 'request', SimpleNamespace(session={})), patch.object(
            module.requests, 'post', return_value=Response()) as post:
        controller._answer_question(wizard, 'fixture question')
        sent = json.loads(post.call_args.kwargs['json']['contents'][0]['parts'][0]['text'])
        assert sent['saved_scratch_preference'] == 'cào ngang'
        results.append('only_saved_preference_sent_for_selected_profile')
    wizard._api_config = lambda: {'provider': 'gemini', 'key': '', 'model': 'gemini-test'}
    with patch.object(module, '_', lambda value: value), patch.object(
            module.requests, 'post') as post:
        ok, text, _ = controller._answer_question(wizard, 'fixture question')
        assert not ok and text and not post.called
        results.append('missing_key_no_http')
    return results
