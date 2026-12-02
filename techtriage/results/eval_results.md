# TechTriage offline evaluation

Held-out test questions: 33 (train: 102), knowledge base: 27 articles.

## Issue classifier

- Test accuracy: **81.8%**
- Majority-class baseline (always 'Wi-Fi'): 54.5%

## Retrieval

| Method | Recall@1 | Recall@3 | Answerable questions escalated |
|---|---|---|---|
| BM25 (all articles) | 66.7% | 84.8% | 0.0% |
| BM25 + classifier routing | 66.7% | 84.8% | 6.1% |
| Embedding (all articles) | 75.8% | 97.0% | 0.0% |
| Embedding + classifier routing | 75.8% | 97.0% | 3.0% |
| Hybrid (all articles) | 78.8% | 87.9% | 0.0% |
| Hybrid + classifier routing | 78.8% | 87.9% | 3.0% |

## Misses (right article not in top 3)

- BM25 (all articles): "got a new macbook how do I get it online in my dorm" expected `wifi_register_stanford`, got ['hw_console_nat', 'wifi_slow_dropping', 'wifi_which_network']
- BM25 (all articles): "can I use eduroam when I visit another university" expected `wifi_eduroam`, got ['wifi_off_campus', 'wifi_eduroam_certificate', 'out_scope']
- BM25 (all articles): "internet is really laggy on eduroam" expected `wifi_slow_dropping`, got ['wifi_visitor_slow', 'wifi_linux', 'wifi_eduroam']
- BM25 (all articles): "my echo dot won't connect to wifi" expected `hw_smart_speaker`, got ['wifi_forget_rejoin', 'wifi_stopped_working', 'hw_find_mac']
- BM25 (all articles): "what's on the dining hall menu" expected `out_scope`, got ['hw_gsb_residents', 'hw_find_mac', 'wifi_which_network']
- BM25 + classifier routing: "got a new macbook how do I get it online in my dorm" expected `wifi_register_stanford`, got ['hw_console_nat', 'wifi_slow_dropping', 'wifi_which_network']
- BM25 + classifier routing: "can I use eduroam when I visit another university" expected `wifi_eduroam`, got ['wifi_off_campus', 'wifi_eduroam_certificate', 'wifi_linux']
- BM25 + classifier routing: "internet is really laggy on eduroam" expected `wifi_slow_dropping`, got ['wifi_visitor_slow', 'wifi_linux', 'wifi_eduroam']
- BM25 + classifier routing: "my echo dot won't connect to wifi" expected `hw_smart_speaker`, got ['wifi_forget_rejoin', 'wifi_stopped_working', 'hw_find_mac']
- BM25 + classifier routing: "what's on the dining hall menu" expected `out_scope`, got ['hw_gsb_residents', 'hw_find_mac', 'wifi_which_network']
- Embedding (all articles): "what's on the dining hall menu" expected `out_scope`, got ['wifi_guest_access', 'hw_gsb_residents', 'hw_smart_speaker']
- Embedding + classifier routing: "what's on the dining hall menu" expected `out_scope`, got ['wifi_guest_access', 'hw_gsb_residents', 'hw_smart_speaker']
- Hybrid (all articles): "can I use eduroam when I visit another university" expected `wifi_eduroam`, got ['wifi_off_campus', 'wifi_eduroam_certificate', 'wifi_linux']
- Hybrid (all articles): "internet is really laggy on eduroam" expected `wifi_slow_dropping`, got ['wifi_visitor_slow', 'wifi_eduroam_certificate', 'wifi_which_network']
- Hybrid (all articles): "my echo dot won't connect to wifi" expected `hw_smart_speaker`, got ['hw_find_mac', 'wifi_stopped_working', 'wifi_forget_rejoin']
- Hybrid (all articles): "what's on the dining hall menu" expected `out_scope`, got ['hw_gsb_residents', 'wifi_which_network', 'hw_find_mac']
- Hybrid + classifier routing: "can I use eduroam when I visit another university" expected `wifi_eduroam`, got ['wifi_off_campus', 'wifi_linux', 'wifi_eduroam_certificate']
- Hybrid + classifier routing: "internet is really laggy on eduroam" expected `wifi_slow_dropping`, got ['wifi_visitor_slow', 'wifi_eduroam_certificate', 'wifi_which_network']
- Hybrid + classifier routing: "my echo dot won't connect to wifi" expected `hw_smart_speaker`, got ['hw_find_mac', 'wifi_stopped_working', 'wifi_forget_rejoin']
- Hybrid + classifier routing: "what's on the dining hall menu" expected `out_scope`, got ['hw_gsb_residents', 'wifi_which_network', 'hw_find_mac']
