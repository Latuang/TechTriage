# TechTriage offline evaluation

Scored on the TRAIN split: 102 questions (classifier trained on 102 train questions), knowledge base: 27 articles.

## Issue classifier

- Accuracy on this split: **100.0%** (training data, so expect it to be high)
- Majority-class baseline (always 'Wi-Fi'): 49.0%

## Retrieval

| Method | Recall@1 | Recall@3 | Answerable questions escalated |
|---|---|---|---|
| BM25 (all articles) | 59.8% | 80.4% | 0.0% |
| BM25 + classifier routing | 64.7% | 87.3% | 6.9% |
| Embedding (all articles) | 74.5% | 92.2% | 0.0% |
| Embedding + classifier routing | 78.4% | 92.2% | 2.9% |
| Hybrid (all articles) | 72.5% | 88.2% | 0.0% |
| Hybrid + classifier routing | 76.5% | 91.2% | 3.9% |

## Misses (right article not in top 3)

- BM25 (all articles): "new student, what network do I connect my laptop to" expected `wifi_which_network`, got ['hw_streaming_tv', 'wifi_slow_dropping', 'hw_printer']
- BM25 (all articles): "how do I register my new laptop on the stanford network" expected `wifi_register_stanford`, got ['wifi_slow_dropping', 'hw_streaming_tv', 'hw_printer']
- BM25 (all articles): "new phone needs to get on stanford wifi" expected `wifi_register_stanford`, got ['wifi_slow_dropping', 'hw_console_register', 'hw_printer']
- BM25 (all articles): "it says my device is not registered for use on the Stanford network" expected `wifi_register_stanford`, got ['hw_console_register', 'wifi_which_network', 'wifi_private_address']
- BM25 (all articles): "where do I register my ipad for wifi" expected `wifi_register_stanford`, got ['wifi_private_address', 'hw_smart_speaker', 'out_scope']
- BM25 (all articles): "the stanford wifi keeps sending me to a welcome page" expected `wifi_register_stanford`, got ['wifi_forget_rejoin', 'wifi_private_address', 'wifi_slow_dropping']
- BM25 (all articles): "changed my sunet password and now wifi won't connect" expected `wifi_forget_rejoin`, got ['wifi_eduroam', 'wifi_linux', 'wifi_stopped_working']
- BM25 (all articles): "how do I make my computer prefer stanford over other networks" expected `wifi_forget_rejoin`, got ['hw_ethernet', 'out_scope', 'wifi_linux']
- BM25 (all articles): "my phone always picks the wrong wifi first" expected `wifi_forget_rejoin`, got ['wifi_register_stanford', 'hw_console_register', 'hw_printer']
- BM25 (all articles): "searchworks articles won't open from my dorm, I'm on visitor wifi" expected `wifi_visitor_slow`, got ['wifi_linux', 'wifi_which_network', 'wifi_forget_rejoin']
- BM25 (all articles): "computer connected fine last quarter but not anymore" expected `wifi_stopped_working`, got ['hw_console_register', 'hw_ethernet', 'out_scope']
- BM25 (all articles): "my connection cuts out every few minutes" expected `wifi_slow_dropping`, got ['wifi_register_stanford', 'wifi_visitor_slow', 'wifi_forget_rejoin']
- BM25 (all articles): "zoom keeps freezing because the wifi is bad" expected `wifi_slow_dropping`, got ['wifi_forget_rejoin', 'wifi_registration_errors', 'wifi_stopped_working']
- BM25 (all articles): "I'm at home and can't open a stanford only website" expected `wifi_off_campus`, got ['wifi_register_stanford', 'hw_smart_speaker', 'out_home_network_device']
- BM25 (all articles): "the registration tool is asking for a mac address what is that" expected `hw_find_mac`, got ['wifi_private_address', 'hw_console_register', 'hw_smart_speaker']
- BM25 (all articles): "do you do tutoring here" expected `out_scope`, got ['wifi_which_network', 'wifi_register_stanford', 'wifi_eduroam']
- BM25 (all articles): "can you help me choose classes" expected `out_scope`, got ['out_after_hours', 'wifi_register_stanford', 'wifi_private_address']
- BM25 (all articles): "can you fix my research group's computer" expected `out_stanford_owned`, got ['out_scope', 'hw_ethernet', 'hw_console_nat']
- BM25 (all articles): "can I set up my own wifi network in the dorm" expected `out_home_network_device`, got ['wifi_forget_rejoin', 'wifi_eduroam_certificate', 'hw_ethernet']
- BM25 (all articles): "I spilled water on my macbook" expected `out_hardware_repair`, got ['wifi_which_network', 'wifi_register_stanford', 'wifi_eduroam']
- BM25 + classifier routing: "new student, what network do I connect my laptop to" expected `wifi_which_network`, got ['hw_streaming_tv', 'wifi_slow_dropping', 'hw_printer']
- BM25 + classifier routing: "it says my device is not registered for use on the Stanford network" expected `wifi_register_stanford`, got ['wifi_which_network', 'wifi_private_address', 'wifi_forget_rejoin']
- BM25 + classifier routing: "the stanford wifi keeps sending me to a welcome page" expected `wifi_register_stanford`, got ['wifi_forget_rejoin', 'wifi_private_address', 'wifi_slow_dropping']
- BM25 + classifier routing: "changed my sunet password and now wifi won't connect" expected `wifi_forget_rejoin`, got ['wifi_eduroam', 'wifi_linux', 'wifi_stopped_working']
- BM25 + classifier routing: "how do I make my computer prefer stanford over other networks" expected `wifi_forget_rejoin`, got ['wifi_linux', 'wifi_private_address', 'wifi_eduroam']
- BM25 + classifier routing: "searchworks articles won't open from my dorm, I'm on visitor wifi" expected `wifi_visitor_slow`, got ['wifi_linux', 'wifi_which_network', 'wifi_forget_rejoin']
- BM25 + classifier routing: "computer connected fine last quarter but not anymore" expected `wifi_stopped_working`, got ['wifi_linux', 'wifi_private_address', 'wifi_registration_errors']
- BM25 + classifier routing: "my connection cuts out every few minutes" expected `wifi_slow_dropping`, got ['wifi_register_stanford', 'wifi_visitor_slow', 'wifi_forget_rejoin']
- BM25 + classifier routing: "zoom keeps freezing because the wifi is bad" expected `wifi_slow_dropping`, got ['wifi_forget_rejoin', 'wifi_registration_errors', 'wifi_stopped_working']
- BM25 + classifier routing: "I'm at home and can't open a stanford only website" expected `wifi_off_campus`, got ['wifi_register_stanford', 'hw_smart_speaker', 'out_home_network_device']
- BM25 + classifier routing: "do you do tutoring here" expected `out_scope`, got ['wifi_which_network', 'wifi_register_stanford', 'wifi_eduroam']
- BM25 + classifier routing: "can I set up my own wifi network in the dorm" expected `out_home_network_device`, got ['wifi_forget_rejoin', 'wifi_eduroam_certificate', 'hw_ethernet']
- BM25 + classifier routing: "I spilled water on my macbook" expected `out_hardware_repair`, got ['wifi_which_network', 'wifi_register_stanford', 'wifi_eduroam']
- Embedding (all articles): "new student, what network do I connect my laptop to" expected `wifi_which_network`, got ['hw_ethernet', 'wifi_register_stanford', 'out_home_network_device']
- Embedding (all articles): "how do I make my computer prefer stanford over other networks" expected `wifi_forget_rejoin`, got ['wifi_register_stanford', 'wifi_off_campus', 'wifi_which_network']
- Embedding (all articles): "the visitor wifi keeps logging me out" expected `wifi_visitor_slow`, got ['wifi_private_address', 'wifi_stopped_working', 'wifi_forget_rejoin']
- Embedding (all articles): "how do I connect my ubuntu laptop to wifi" expected `wifi_linux`, got ['hw_find_mac', 'hw_ethernet', 'wifi_register_stanford']
- Embedding (all articles): "arch linux wifi setup on campus" expected `wifi_linux`, got ['wifi_register_stanford', 'wifi_which_network', 'wifi_slow_dropping']
- Embedding (all articles): "I'm at home and can't open a stanford only website" expected `wifi_off_campus`, got ['wifi_visitor_slow', 'wifi_register_stanford', 'hw_console_register']
- Embedding (all articles): "urgent wifi issue after hours" expected `out_after_hours`, got ['wifi_slow_dropping', 'wifi_stopped_working', 'wifi_registration_errors']
- Embedding (all articles): "my smart plug needs a wifi password and stanford doesn't have one" expected `out_home_network_device`, got ['wifi_register_stanford', 'wifi_private_address', 'wifi_which_network']
- Embedding + classifier routing: "new student, what network do I connect my laptop to" expected `wifi_which_network`, got ['hw_ethernet', 'wifi_register_stanford', 'out_home_network_device']
- Embedding + classifier routing: "how do I make my computer prefer stanford over other networks" expected `wifi_forget_rejoin`, got ['wifi_register_stanford', 'wifi_off_campus', 'wifi_which_network']
- Embedding + classifier routing: "the visitor wifi keeps logging me out" expected `wifi_visitor_slow`, got ['wifi_private_address', 'wifi_stopped_working', 'wifi_forget_rejoin']
- Embedding + classifier routing: "how do I connect my ubuntu laptop to wifi" expected `wifi_linux`, got ['wifi_register_stanford', 'wifi_which_network', 'wifi_forget_rejoin']
- Embedding + classifier routing: "arch linux wifi setup on campus" expected `wifi_linux`, got ['wifi_register_stanford', 'wifi_which_network', 'wifi_slow_dropping']
- Embedding + classifier routing: "I'm at home and can't open a stanford only website" expected `wifi_off_campus`, got ['wifi_visitor_slow', 'wifi_register_stanford', 'hw_console_register']
- Embedding + classifier routing: "urgent wifi issue after hours" expected `out_after_hours`, got ['wifi_slow_dropping', 'wifi_stopped_working', 'wifi_registration_errors']
- Embedding + classifier routing: "my smart plug needs a wifi password and stanford doesn't have one" expected `out_home_network_device`, got ['wifi_register_stanford', 'wifi_private_address', 'wifi_which_network']
- Hybrid (all articles): "new student, what network do I connect my laptop to" expected `wifi_which_network`, got ['hw_streaming_tv', 'hw_printer', 'wifi_register_stanford']
- Hybrid (all articles): "changed my sunet password and now wifi won't connect" expected `wifi_forget_rejoin`, got ['wifi_eduroam', 'out_personal_accounts', 'wifi_linux']
- Hybrid (all articles): "how do I make my computer prefer stanford over other networks" expected `wifi_forget_rejoin`, got ['wifi_private_address', 'hw_console_register', 'hw_ethernet']
- Hybrid (all articles): "computer connected fine last quarter but not anymore" expected `wifi_stopped_working`, got ['hw_console_register', 'wifi_registration_errors', 'out_scope']
- Hybrid (all articles): "my connection cuts out every few minutes" expected `wifi_slow_dropping`, got ['wifi_visitor_slow', 'wifi_forget_rejoin', 'hw_console_nat']
- Hybrid (all articles): "how do I connect my ubuntu laptop to wifi" expected `wifi_linux`, got ['hw_printer', 'wifi_register_stanford', 'hw_find_mac']
- Hybrid (all articles): "arch linux wifi setup on campus" expected `wifi_linux`, got ['wifi_register_stanford', 'wifi_which_network', 'out_home_network_device']
- Hybrid (all articles): "do you do tutoring here" expected `out_scope`, got ['wifi_register_stanford', 'wifi_eduroam', 'wifi_which_network']
- Hybrid (all articles): "can you fix my research group's computer" expected `out_stanford_owned`, got ['out_scope', 'hw_console_nat', 'hw_console_register']
- Hybrid (all articles): "my smart plug needs a wifi password and stanford doesn't have one" expected `out_home_network_device`, got ['hw_ethernet', 'hw_streaming_tv', 'hw_printer']
- Hybrid (all articles): "can I set up my own wifi network in the dorm" expected `out_home_network_device`, got ['hw_ethernet', 'wifi_forget_rejoin', 'wifi_register_stanford']
- Hybrid (all articles): "I spilled water on my macbook" expected `out_hardware_repair`, got ['wifi_register_stanford', 'wifi_stopped_working', 'wifi_slow_dropping']
- Hybrid + classifier routing: "new student, what network do I connect my laptop to" expected `wifi_which_network`, got ['hw_streaming_tv', 'hw_printer', 'wifi_register_stanford']
- Hybrid + classifier routing: "changed my sunet password and now wifi won't connect" expected `wifi_forget_rejoin`, got ['wifi_eduroam', 'wifi_linux', 'wifi_stopped_working']
- Hybrid + classifier routing: "how do I make my computer prefer stanford over other networks" expected `wifi_forget_rejoin`, got ['wifi_linux', 'wifi_private_address', 'wifi_register_stanford']
- Hybrid + classifier routing: "computer connected fine last quarter but not anymore" expected `wifi_stopped_working`, got ['wifi_registration_errors', 'wifi_linux', 'wifi_slow_dropping']
- Hybrid + classifier routing: "arch linux wifi setup on campus" expected `wifi_linux`, got ['wifi_register_stanford', 'wifi_which_network', 'out_home_network_device']
- Hybrid + classifier routing: "do you do tutoring here" expected `out_scope`, got ['wifi_register_stanford', 'wifi_eduroam', 'wifi_which_network']
- Hybrid + classifier routing: "my smart plug needs a wifi password and stanford doesn't have one" expected `out_home_network_device`, got ['hw_ethernet', 'hw_streaming_tv', 'hw_printer']
- Hybrid + classifier routing: "can I set up my own wifi network in the dorm" expected `out_home_network_device`, got ['hw_ethernet', 'wifi_forget_rejoin', 'wifi_register_stanford']
- Hybrid + classifier routing: "I spilled water on my macbook" expected `out_hardware_repair`, got ['wifi_register_stanford', 'wifi_stopped_working', 'wifi_slow_dropping']
