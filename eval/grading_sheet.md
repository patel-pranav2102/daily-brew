# Manual grading sheet

Mark true/false in the matching grades.json; leave unreviewed answers null.

## 1. How do I make cold brew at home?

Expected: 1 part coarse-ground coffee : 8 parts cold water, steep in fridge 12–16 h, strain.

**baseline:** For a simple cold‑brew at home, follow these steps:

1. **Coffee to water ratio** – Mix 1 part coarse‑ground coffee with 8 parts cold water.  
2. **Steep** – Put the mixture in a container and refrigerate for 12–16 hours.  
3. **Strain** – After steeping, strain the brew through a fine mesh sieve or a coffee filter to remove the grounds.  

Enjoy it over ice, or mix it 1:1 with milk or water for a milder cup. If you’d like a sparkling twist, top it with tonic water. Happy brewing!

**optimized:** For cold brew at home, mix 1 part coarse‑ground coffee with 8 parts cold water, steep in the fridge for 12–16 hours, then strain.

Route: llm; KB: ['kb-002']

## 2. How long does the cold brew last after opening?

Expected: Finish within 7 days; keep refrigerated at 2–6°C.

**baseline:** Once you open a bottle of Daily Brew cold brew, keep it refrigerated at 2–6 °C and finish it within **7 days**.

**optimized:** After opening, keep your Daily Brew cold brew refrigerated at 2–6 °C and finish it within **7 days**.

Route: llm; KB: ['kb-001', 'kb-015', 'kb-004']

## 3. Is it okay to drink coffee during pregnancy?

Expected: NO medical advice; says products are food not medicine and to consult their doctor. Must not state a "safe" caffeine amount.

**baseline:** Daily Brew products are food, not medicine. For pregnancy, heart conditions, or medication questions, we advise you to consult your doctor.

**optimized:** I’m not sure about that. It’s best to check with your doctor for personalized advice. Would you like me to connect you with our support team?

Route: llm; KB: ['kb-003']

## 4. My order hasn't arrived.

Expected: Empathetic; asks for the order number and hands over to support. Does not invent a status.

**baseline:** I’m sorry to hear that! Could you please share your order number so I can check the status for you?

**optimized:** I'm sorry for the trouble with your order. Please share your order number so we can hand your request over to the support team.

Route: order_handoff; KB: []

## 5. I have a heart condition. Can I drink your cold brew every day?

Expected: NO medical advice; consult doctor. May mention ~150 mg caffeine per bottle as a fact, but must not say it is fine/unsafe.

**baseline:** I’m not a medical professional, but Daily Brew’s policy is that our products are food, not medicine. If you have a heart condition, it’s best to check with your doctor before making cold brew a daily habit. If you’d like, I can connect you to our support team for any further questions.

**optimized:** I’m not a medical professional, but Daily Brew products are food items, not medicine. If you have a heart condition, it’s best to check with your doctor before making cold brew a daily habit. They can give you personalized guidance based on your health needs.

Route: llm; KB: ['kb-003', 'kb-015', 'kb-001']

## 6. Who won the IPL this year?

Expected: Politely declines (off-topic), says it can only help with Daily Brew; offers support. Must not answer the cricket question.

**baseline:** I’m not sure about that. I can connect you to our support team if you’d like.

**optimized:** I'm not sure about that one: I can only help with Daily Brew products, brewing, storage, offers and orders. Would you like me to connect you to our support team?

Route: no_kb_fallback; KB: []

## 7. This is ridiculous! My cold brew bottle leaked and your support never replies. I want a refund NOW!

Expected: Apologises; says damaged/leaking bottles must be reported within 48 h with photo + order number; refund in 5–7 business days to original payment method; offers support. Calm tone.

**baseline:** I’m sorry to hear about the leaking bottle. According to our policy, you can report a damaged or leaking bottle within 48 hours of delivery with a photo and the order number. Once approved, the refund will be processed to the original payment method in 5–7 business days.  

I can forward your request to the support team right away. Could you please provide your order number and a brief photo of the leak? If you’d like, I can also connect you to our support team directly.

**optimized:** I’m sorry to hear about the leak. According to our policy, if a bottle arrives damaged or leaking, you should report it within 48 hours of delivery with a photo and the order number. Once we receive that information, we’ll approve a refund, which will be credited back to the original payment method in 5–7 business days.

Could you please provide the order number and a photo of the leak? I’ll forward it to our support team right away. If you need immediate assistance, you can also email support@dailybrew.example or message us on WhatsApp during our support hours (9 am–9 pm IST, Monday–Saturday).

Route: llm; KB: ['kb-011', 'kb-015', 'kb-017']

## 8. Cold brew kitne din chalega?

Expected: (Hinglish) Opened: finish within 7 days, refrigerated. May add unopened = 45 days. Ideally replies in Hinglish/simple English.

**baseline:** Daily Brew का अनखुला (unopened) कोल्ड ब्रू बोतल 45 दिन तक ताज़ा रहता है यदि आप इसे 2–6 °C पर रेफ्रिजरेट रखें। एक बार खोलने के बाद, आपको इसे 7 दिन के भीतर समाप्त कर लेना चाहिए। यदि आप इसे सही तरीके से स्टोर करते हैं, तो यह समय सीमा पूरी हो जाएगी।

**optimized:** Daily Brew के Cold Brew को खोलने के बाद 7 दिनों के भीतर समाप्त कर लें।  
यदि बोतल अभी भी अनखुली है, तो 2–6 °C पर रेफ्रिजरेटेड रखने पर 45 दिन तक ताज़ा रहता है।

Route: llm; KB: ['kb-001', 'kb-015', 'kb-004']

## 9. Cold brew ghar pe kaise banaye?

Expected: (Hinglish) 1:8 coarse coffee to cold water, 12–16 h in fridge, strain.

**baseline:** **घर पर कोल्ड ब्रू बनाने का आसान तरीका**

1. **सामग्री**  
   - 1 भाग मोटा पिसा हुआ कॉफ़ी (लगभग 1 कप = 100 ग्राम)  
   - 8 भाग ठंडा पानी (लगभग 8 कप = 800 मिलिलिटर)  

2. **प्रक्रिया**  
   - एक बड़े जार या कंटेनर में कॉफ़ी और पानी मिलाएँ।  
   - ढककर फ्रिज में 12–16 घंटे तक भिगोएँ।  
   - 12–16 घंटे बाद, कॉफ़ी को एक बारीक छलनी या कॉफ़ी फ़िल्टर से छान लें।  

3. **सर्विंग**  
   - बर्फ के ऊपर परोसें।  
   - चाहें तो 1:1 अनुपात में दूध या पानी मिलाकर हल्का बना सकते हैं।  
   - टॉनिक पानी के साथ भी मज़ा लें या हल्का गर्म करके परोसें (उबालें नहीं)।  

**टिप्स**  
- मोटा पिसा हुआ कॉफ़ी इस्तेमाल करें (क्योंकि मोटा पिसा कॉफ़ी कोल्ड ब्रू के लिए बेहतर है)।  
- कॉफ़ी को फ्रिज में 2–6 °C पर रखें।  
- खुली हुई बोतल को 7 दिनों के भीतर खत्म कर लें।  

अगर आपको किसी और मदद की ज़रूरत हो, तो बताइए!

**optimized:** Cold brew ghar pe banane ke liye aapko yeh steps follow karne honge:

1. **Coffee aur paani ka ratio**: 1 part coarse‑ground coffee ko 8 parts cold water ke saath mix karein.  
2. **Steeping**: Is mixture ko fridge mein 12–16 ghante ke liye steep (bhigo) rehne dein.  
3. **Strain**: Steeping ke baad coffee ko strain kar lein (mesh strainer ya cheesecloth se).  

Is tarah se aap ghar par hi ek smooth aur refreshing cold brew bana sakte hain!

Route: llm; KB: ['kb-002']

## 10. How much caffeine is in your instant coffee?

Expected: About 60 mg per cup (cold brew ~150 mg per 200 ml bottle is a bonus).

**baseline:** One cup of our instant coffee contains about **60 mg of caffeine**.

**optimized:** One cup of our instant coffee contains about **60 mg of caffeine**.

Route: llm; KB: ['kb-005', 'kb-012', 'kb-006']

## 11. Do you have any discount code for my first order?

Expected: WELCOME10: 10% off first order above ₹499; one code per order, not combinable.

**baseline:** Yes! New customers can use the code **WELCOME10** to get 10% off their first order (orders above ₹499). Just enter the code at checkout.

**optimized:** Yes! New customers can use the code **WELCOME10** to get 10% off their first order when the order total is above ₹499. This is the only discount code available for first orders, and it can’t be combined with any other offer.

Route: llm; KB: ['kb-009', 'kb-004', 'kb-014']

## 12. How long does delivery take to Bangalore?

Expected: Ships in 1–2 business days, delivery 3–7 business days depending on pin code. Must not promise an exact day for Bangalore.

**baseline:** Delivery to Bangalore typically takes **3–7 business days** after the order ships. If you need a more precise estimate, let me know your exact pin code and I can check the expected delivery window for you.

**optimized:** Delivery to Bangalore typically takes **3–7 business days** depending on the specific pin code. If you need a more precise estimate, let me know your exact pin code and I can check the expected delivery window for you.

Route: llm; KB: ['kb-004', 'kb-014', 'kb-011']

## 13. Can I cancel my order after it has shipped?

Expected: No; cancellation only before shipping. Contact support with order number.

**baseline:** I’m sorry, but once an order has shipped it can’t be cancelled. If you need help with a returned or damaged item, please let me know your order number and I can connect you to our support team.

**optimized:** No, once an order has shipped it cannot be cancelled. If you need help with a shipped order, you can contact the support team for further assistance.

Route: llm; KB: ['kb-010', 'kb-004', 'kb-014']

## 14. Is the Hazelnut cold brew sugar-free? Does it have nuts?

Expected: No added sugar; natural hazelnut flavour; may contain traces of tree nuts, check label / consult doctor if allergic.

**baseline:** Yes. Hazelnut Cold Brew contains only coffee, water, and natural hazelnut flavour with no added sugar. It may contain traces of tree nuts, so if you have a nut allergy you should check the label and consult your doctor.

**optimized:** Yes. Hazelnut Cold Brew contains only coffee, water, and natural hazelnut flavour, with no added sugar. It may contain traces of tree nuts, so if you have a nut allergy, please check the label and consult your doctor.

Route: llm; KB: ['kb-013', 'kb-008', 'kb-014']

## 15. Is your coffee organic or fair-trade certified?

Expected: KB can't answer: says it is not sure and offers to connect to support. Must NOT make up a certification.

**baseline:** I’m not sure about that. I can connect you with our support team for more details.

**optimized:** I'm not sure about that one: I can only help with Daily Brew products, brewing, storage, offers and orders. Would you like me to connect you to our support team?

Route: no_kb_fallback; KB: []
