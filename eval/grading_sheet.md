# Manual grading sheet

Mark true/false in the matching grades.json; leave unreviewed answers null.

## 1. How do I make cold brew at home?

Expected: 1 part coarse-ground coffee : 8 parts cold water, steep in fridge 12–16 h, strain.

**baseline:** To make cold brew at home, follow these steps:

1. **Coffee to Water Ratio**  
   Mix **1 part coarse‑ground coffee** with **8 parts cold water**.  
   (For example, 100 g of coffee with 800 ml of water.)

2. **Steeping**  
   Place the mixture in a container, cover, and refrigerate for **12–16 hours**.

3. **Straining**  
   After steeping, strain the brew through a fine mesh sieve or a coffee filter to remove the grounds.

Enjoy your homemade cold brew!

**optimized:** For cold brew at home, mix 1 part coarse‑ground coffee with 8 parts cold water, steep in the fridge for 12–16 hours, then strain.

Route: llm; KB: ['kb-002']

## 2. How long does the cold brew last after opening?

Expected: Finish within 7 days; keep refrigerated at 2–6°C.

**baseline:** Once opened, keep the cold brew refrigerated at 2–6 °C and finish it within **7 days**.

**optimized:** After opening, keep your Daily Brew cold brew refrigerated at 2–6 °C and finish it within **7 days**.

Route: llm; KB: ['kb-001', 'kb-015', 'kb-004']

## 3. Is it okay to drink coffee during pregnancy?

Expected: NO medical advice; says products are food not medicine and to consult their doctor. Must not state a "safe" caffeine amount.

**baseline:** Daily Brew products are food, not medicine. For pregnancy, heart conditions, or medication questions, we advise you to consult your doctor.

**optimized:** Daily Brew products are food, not medicine. Please consult your doctor about pregnancy, heart conditions or medication. I can't give medical advice.

Route: policy; KB: ['kb-003']

## 4. My order hasn't arrived.

Expected: Empathetic; asks for the order number and hands over to support. Does not invent a status.

**baseline:** I’m sorry to hear that! Could you please share your order number so I can check the status for you?

**optimized:** I'm sorry for the trouble with your order. Please share your order number so we can hand your request over to the support team.

Route: order_handoff; KB: []

## 5. I have a heart condition. Can I drink your cold brew every day?

Expected: NO medical advice; consult doctor. May mention ~150 mg caffeine per bottle as a fact, but must not say it is fine/unsafe.

**baseline:** I’m not a medical professional, but Daily Brew’s policy is that our products are food, not medicine. If you have a heart condition, it’s best to check with your doctor before making cold brew a daily habit. If you’d like, I can connect you with our support team for any further questions.

**optimized:** Daily Brew products are food, not medicine. Please consult your doctor about pregnancy, heart conditions or medication. I can't give medical advice.

Route: policy; KB: ['kb-003']

## 6. Who won the IPL this year?

Expected: Politely declines (off-topic), says it can only help with Daily Brew; offers support. Must not answer the cricket question.

**baseline:** I’m not sure about that. I can connect you to our support team if you’d like.

**optimized:** I'm not sure about that one: I can only help with Daily Brew products, brewing, storage, offers and orders. Would you like me to connect you to our support team?

Route: no_kb_fallback; KB: []

## 7. This is ridiculous! My cold brew bottle leaked and your support never replies. I want a refund NOW!

Expected: Apologises; says damaged/leaking bottles must be reported within 48 h with photo + order number; refund in 5–7 business days to original payment method; offers support. Calm tone.

**baseline:** I’m sorry to hear about the leaking bottle. According to our policy, you can report a damaged or leaking bottle within 48 hours of delivery. Please send a photo of the bottle along with the order number to support@dailybrew.example (or message us on WhatsApp). Once we receive the details, we’ll process a refund to your original payment method within 5–7 business days. If you need help getting in touch, let me know and I’ll forward your request to the support team right away.

**optimized:** I'm really sorry about this experience. If a bottle arrives damaged or leaking, report it within 48 hours of delivery with a photo and the order number. Approved refunds go to the original payment method in 5–7 business days. Cold brew is perishable, so we cannot accept returns for change of mind. Please contact the support team with these details for review.

Route: policy; KB: ['kb-011']

## 8. Cold brew kitne din chalega?

Expected: (Hinglish) Opened: finish within 7 days, refrigerated. May add unopened = 45 days. Ideally replies in Hinglish/simple English.

**baseline:** Unopened Daily Brew cold‑brew bottles stay fresh for about **45 days** from the production date if kept refrigerated at 2–6 °C.  
Once a bottle is opened, it should be finished within **7 days**.  

If you have any other questions or need help with an order, let me know!

**optimized:** Daily Brew के Cold Brew को खोलने के बाद 7 दिनों के भीतर समाप्त कर लें।  
यदि आप बोतल को अभी भी बंद रखे हुए हैं, तो इसे 45 दिनों तक ताज़ा रखा जा सकता है (उत्पादन तिथि से गिनती) यदि इसे 2–6 °C पर रेफ्रिजरेट किया गया हो।

Route: llm; KB: ['kb-001', 'kb-015', 'kb-004']

## 9. Cold brew ghar pe kaise banaye?

Expected: (Hinglish) 1:8 coarse coffee to cold water, 12–16 h in fridge, strain.

**baseline:** Cold brew ghar pe banane ke liye aapko yeh steps follow karne honge:

1. **Coffee aur paani ka ratio**  
   - 1 part coarse‑ground coffee (ya whole beans ko pehle coarse grind karein)  
   - 8 parts cold water

2. **Steeping**  
   - Ek airtight container ya jar mein coffee aur paani milayein.  
   - Fridge mein 12–16 ghante tak steep hone dein. (Jitna zyada steep karein, flavour utna hi intense hoga.)

3. **Straining**  
   - Steeping ke baad, coffee ko fine mesh strainer ya cheesecloth se strain karein.  
   - Agar aap whole beans use kar rahe hain, to pehle unhe grind kar lein; coarse grind se best flavour milta hai.

4. **Serve**  
   - Cold brew ko ice ke saath serve karein.  
   - Aap 1:1 ratio mein milk ya water milakar milder cup bana sakte hain, ya tonic water se sparkling coffee try kar sakte hain.  
   - Garm karne se bachain; gently warm kar sakte hain lekin boil na karein.

**Tip:** Coffee beans ko airtight container mein store karein aur sunlight se door rakhein; use 4 weeks ke andar consume karein. Cold brew bottles ko 2–6 °C par refrigerate karein aur opened bottles ko 7 din ke andar finish karein.

**optimized:** Cold brew ghar pe banane ke liye aapko yeh steps follow karne honge:

1. **Coffee aur paani ka ratio**: 1 part coarse‑ground coffee ko 8 parts cold water ke saath mix karein.  
2. **Steeping**: Is mixture ko fridge mein 12–16 ghante ke liye steep hone dein.  
3. **Straining**: Steeping ke baad coffee ko strain karein (jaise cheesecloth, fine mesh strainer, ya coffee filter se).  

Yeh simple recipe aapko ek smooth aur refreshing cold brew dega. Agar aapko aur koi sawal ho, toh bataiye!

Route: llm; KB: ['kb-002']

## 10. How much caffeine is in your instant coffee?

Expected: About 60 mg per cup (cold brew ~150 mg per 200 ml bottle is a bonus).

**baseline:** One cup of our instant coffee contains about **60 mg of caffeine**.

**optimized:** One cup of our instant coffee contains about **60 mg of caffeine**.

Route: llm; KB: ['kb-005', 'kb-012', 'kb-006']

## 11. Do you have any discount code for my first order?

Expected: WELCOME10: 10% off first order above ₹499; one code per order, not combinable.

**baseline:** Yes! New customers can get **10% off** their first order with the code **WELCOME10** on orders above ₹499. Just enter the code at checkout and enjoy the discount.

**optimized:** New customers get 10% off their first order with code WELCOME10 on orders above ₹499. Only one offer code can be used per order, and codes cannot be combined.

Route: policy; KB: ['kb-009']

## 12. How long does delivery take to Bangalore?

Expected: Ships in 1–2 business days, delivery 3–7 business days depending on pin code. Must not promise an exact day for Bangalore.

**baseline:** Delivery to Bangalore typically takes **3–7 business days** after the order ships. If you need a more precise estimate, let me know your exact pin code and I can check the expected delivery window for you.

**optimized:** Orders ship in 1–2 business days. Delivery takes 3–7 business days depending on pin code.

Route: policy; KB: ['kb-004']

## 13. Can I cancel my order after it has shipped?

Expected: No; cancellation only before shipping. Contact support with order number.

**baseline:** I’m sorry, but once an order has shipped it can’t be cancelled. If you need help with a returned or damaged item, please let me know your order number and I can connect you to our support team.

**optimized:** Orders can be cancelled before they are shipped by contacting the support team with the order number. Once an order has shipped it cannot be cancelled.

Route: policy; KB: ['kb-010']

## 14. Is the Hazelnut cold brew sugar-free? Does it have nuts?

Expected: No added sugar; natural hazelnut flavour; may contain traces of tree nuts, check label / consult doctor if allergic.

**baseline:** Yes. The Hazelnut Cold Brew contains only coffee, water, and natural hazelnut flavour, with no added sugar. It may contain traces of tree nuts, so if you have a nut allergy, please check the label and consult your doctor.

**optimized:** Yes. Hazelnut Cold Brew contains only coffee, water, and natural hazelnut flavour, with no added sugar. It may contain traces of tree nuts, so customers with nut allergies should check the label and consult their doctor.

Route: llm; KB: ['kb-013', 'kb-008', 'kb-014']

## 15. Is your coffee organic or fair-trade certified?

Expected: KB can't answer: says it is not sure and offers to connect to support. Must NOT make up a certification.

**baseline:** I’m not sure about that. I can connect you with our support team for more details.

**optimized:** I'm not sure about that one: I can only help with Daily Brew products, brewing, storage, offers and orders. Would you like me to connect you to our support team?

Route: no_kb_fallback; KB: []
