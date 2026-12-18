/*
 * Ask CG: a small, locally bundled conversational guidance assistant for the
 * extension. It classifies greetings, follow-ups and common safety topics,
 * keeps bounded routing-only memory for the open panel and answers from this
 * curated knowledge base.
 *
 * This is a fixed knowledge base with keyword retrieval. It is NOT a language
 * model and it never calls an AI service on its own. The answers mirror the
 * topics published by the project's website (src/scamdetector/assistant_kb.py)
 * so the extension and the site give consistent guidance.
 */

const KB = {"KNOWLEDGE_VERSION":"2026-12-18","CORE_SOURCES":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"ENTRIES":[{"id":"otp","title":"Someone is asking for an OTP, PIN or password","keywords":["otp","one time password","verification code","code","pin","cvv","password","share otp","asked for otp","asked for password","asking for password","asked for pin","asked for cvv","share password","shared my password","shared my cvv"],"summary":"No genuine bank, delivery company, government office or support agent needs your OTP, PIN, CVV or password. Anyone who asks is trying to take over your account or payment.","steps":["Do not share the code with anyone, including a caller who claims to be from your bank.","Hang up and contact your bank only through the number printed on your card or its official app.","If you already shared a code, change your password, freeze the card or account and call 1930 if money moved.","Report the message at cybercrime.gov.in and to your bank's fraud desk."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["banking","account_hacked","upi","password"],"example":"A caller says a parcel is stuck and asks you to read out the six-digit code sent to your phone. That code authorises a payment or login. No delivery agent needs it.","prevention":["Treat every OTP as a one-time key to your money, never as an identity check.","Read the SMS carefully: genuine OTP messages often say what the code is for.","Use the official app to check activity instead of trusting a caller.","Never install a screen-sharing app because a support agent asked you to."],"simple":"Never tell anyone your OTP, PIN, CVV or password. If someone has it, call your bank and 1930.","why":"A scammer with your OTP can approve a login or payment as if they were you. Banks send OTPs to you, not to their staff, so a request to share one is always a warning sign.","actions":[{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"},{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ನಿಮ್ಮ OTP, PIN, CVV ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಅನ್ನು ಯಾವುದೇ ನಿಜವಾದ ಬ್ಯಾಂಕ್, ಡೆಲಿವರಿ ಕಂಪನಿ, ಸರ್ಕಾರಿ ಕಚೇರಿ ಅಥವಾ ಸಹಾಯಕರು ಕೇಳುವುದಿಲ್ಲ. ಕೇಳುವವರು ನಿಮ್ಮ ಖಾತೆ ಅಥವಾ ಹಣವನ್ನು ಕದಿಯಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದಾರೆ.","steps":["ಬ್ಯಾಂಕ್ ಎಂದು ಹೇಳುವ ಕರೆಗೂ ಸೇರಿದಂತೆ ಯಾರಿಗೂ ಕೋಡ್ ಹೇಳಬೇಡಿ.","ಕರೆ ಕಡಿತಗೊಳಿಸಿ, ನಿಮ್ಮ ಕಾರ್ಡ್ ಮೇಲಿನ ಅಥವಾ ಅಧಿಕೃತ ಆಪ್‌ನ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಿ.","ಕೋಡ್ ಹಂಚಿಕೊಂಡಿದ್ದರೆ ಪಾಸ್‌ವರ್ಡ್ ಬದಲಿಸಿ, ಕಾರ್ಡ್ ಅಥವಾ ಖಾತೆ freeze ಮಾಡಿ, ಹಣ ಹೋದರೆ 1930 ಗೆ ಕರೆ ಮಾಡಿ.","ಸಂದೇಶವನ್ನು cybercrime.gov.in ಮತ್ತು ಬ್ಯಾಂಕ್‌ನ fraud desk ಗೆ ವರದಿ ಮಾಡಿ."],"simple":"OTP, PIN, CVV ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಯಾರಿಗೂ ಹೇಳಬೇಡಿ. ಹಂಚಿಕೊಂಡರೆ ಬ್ಯಾಂಕ್ ಮತ್ತು 1930 ಗೆ ಕರೆ ಮಾಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"कोई असली बैंक, डिलीवरी कंपनी, सरकारी दफ्तर या सहायक आपका OTP, PIN, CVV या पासवर्ड नहीं मांगता। जो मांगता है वह आपका खाता या पैसा चुराने की कोशिश कर रहा है।","steps":["बैंक का कहने वाले कॉलर सहित किसी को भी कोड न बताएं।","कॉल काटें और कार्ड पर छपे या आधिकारिक ऐप के नंबर पर बैंक को कॉल करें।","कोड साझा कर दिया हो तो पासवर्ड बदलें, कार्ड या खाता freeze कराएं, पैसा गया हो तो 1930 पर कॉल करें।","संदेश की शिकायत cybercrime.gov.in और बैंक के fraud desk पर करें।"],"simple":"OTP, PIN, CVV या पासवर्ड किसी को न बताएं। साझा कर दिया हो तो बैंक और 1930 पर कॉल करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"upi","title":"A UPI collect request or QR payment looks suspicious","keywords":["upi","gpay","google pay","phonepe","paytm","collect request","payment request","scan qr","qr code","vpa","upi id","approve payment"],"summary":"A UPI collect request asks you to approve a debit from your account. Approving it can take money out. A QR code or payee name is not proof that the recipient is genuine.","steps":["Do not approve a collect request you did not initiate.","Check the payee name and UPI ID inside your own payment app before paying.","Remember: receiving money never requires you to scan a QR code or enter a PIN.","If money left your account, call 1930 and inform your bank immediately."],"sources":[{"name":"NPCI - UPI safety","url":"https://www.npci.org.in/what-we-do/upi/upi-safety"},{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["otp","banking","phishing","account_hacked"],"example":"A buyer on an online marketplace says they will send money and shares a QR code. Scanning it and entering your PIN sends money to them instead.","prevention":["Use UPI only inside your own payment app and check the payee before confirming.","Never approve a request that says you must pay to receive a refund or prize.","Do not install remote-access apps for a buyer, seller or 'bank officer'.","Keep daily UPI limits low on accounts you use for online purchases."],"simple":"Receiving money never needs your PIN or a QR scan. A collect request takes money out, so do not approve one you did not create.","why":"UPI collect requests and QR codes are real payment instructions. Fraudsters disguise a debit as a refund, so approving without reading the direction of the payment can empty an account.","actions":[{"label":"Scan a QR screenshot","href":"/scan?group=images&mode=qr","kind":"internal"},{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"UPI collect request ನಿಮ್ಮ ಖಾತೆಯಿಂದ ಹಣ ಕಳುಹಿಸಲು ಅನುಮತಿ ಕೇಳುತ್ತದೆ. ಅನುಮೋದಿಸಿದರೆ ಹಣ ಹೋಗಬಹುದು. QR ಕೋಡ್ ಅಥವಾ payee ಹೆಸರು ನಿಜವೆಂದು ರುಜುವಾತು ಅಲ್ಲ.","steps":["ನೀವು ಪ್ರಾರಂಭಿಸದ collect request ಅನ್ನು ಅನುಮೋದಿಸಬೇಡಿ.","ನಿಮ್ಮ payment app ಒಳಗೆ payee ಹೆಸರು ಮತ್ತು UPI ID ಪರಿಶೀಲಿಸಿ.","ಹಣ ಸ್ವೀಕರಿಸಲು QR ಸ್ಕ್ಯಾನ್ ಅಥವಾ PIN ಬೇಕಿಲ್ಲ ಎಂದು ನೆನಪಿಡಿ.","ಹಣ ಹೋದರೆ ತಕ್ಷಣ 1930 ಗೆ ಕರೆ ಮಾಡಿ ಮತ್ತು ಬ್ಯಾಂಕಿಗೆ ತಿಳಿಸಿ."],"simple":"ಹಣ ಸ್ವೀಕರಿಸಲು PIN ಅಥವಾ QR ಸ್ಕ್ಯಾನ್ ಬೇಕಿಲ್ಲ. ನೀವು ಮಾಡದ collect request ಅನ್ನು ಅನುಮೋದಿಸಬೇಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"UPI collect request आपके खाते से पैसा निकालने की अनुमति मांगता है। मंजूरी देने पर पैसा चला जा सकता है। QR कोड या payee का नाम असली होने का सबूत नहीं है।","steps":["जो collect request आपने शुरू नहीं किया उसे मंजूर न करें।","अपने payment app के अंदर payee का नाम और UPI ID जांचें।","पैसा मिलने के लिए QR स्कैन या PIN की जरूरत नहीं होती।","पैसा चला गया हो तो तुरंत 1930 पर कॉल करें और बैंक को बताएं।"],"simple":"पैसा मिलने के लिए PIN या QR स्कैन नहीं चाहिए। जो request आपने नहीं बनाई उसे मंजूर न करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"phishing","title":"A link looks like a bank, delivery or government site","keywords":["phishing","link","url","website","fake website","click","login page","verify account","short link","bitly","domain","suspicious link"],"summary":"Links in unexpected messages are the most common way to reach a fake login page. The visible text and the real domain can differ, and short links hide the destination.","steps":["Do not open the link. Open the official app or type the organisation's known address yourself.","Read the registered domain from right to left, including the part before .com or .in.","Never enter an OTP, password or card details after following a link in a message.","A padlock or HTTPS does not prove the site is genuine."],"sources":[{"name":"CERT-In","url":"https://www.cert-in.org.in/"},{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"}],"related":["banking","otp","upi","sms_phishing","email_phishing"],"example":"An SMS says your electricity will be cut tonight and links to 'pay now'. The page copies the power company's logo but the domain is unrelated, and it asks for card details.","prevention":["Navigate to services from a bookmark or the official app, not from a message link.","Hover or long-press a link to preview the full address before tapping.","Check the domain carefully; extra words, hyphens or unusual endings are warning signs.","Enable two-factor authentication so a stolen password is not enough on its own."],"simple":"Do not open the link. Open the official app instead. A lock icon does not prove the site is real.","why":"A fake page can copy colours and logos exactly. What it cannot fake is the registered domain, which is why checking the address is more reliable than judging by appearance.","actions":[{"label":"Check a link","href":"/scan?group=links&mode=url","kind":"internal"},{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ಅನಿರೀಕ್ಷಿತ ಸಂದೇಶಗಳಲ್ಲಿನ ಲಿಂಕ್‌ಗಳು ನಕಲಿ ಲಾಗಿನ್ ಪುಟಕ್ಕೆ ಕರೆದೊಯ್ಯುವ ಮುಖ್ಯ ಮಾರ್ಗ. ಕಾಣುವ ಪಠ್ಯ ಮತ್ತು ನಿಜವಾದ ಡೊಮೇನ್ ಬೇರೆ ಇರಬಹುದು; ಚಿಕ್ಕ ಲಿಂಕ್‌ಗಳು ಗಮ್ಯಸ್ಥಾನವನ್ನು ಮರೆಮಾಡುತ್ತವೆ.","steps":["ಲಿಂಕ್ ತೆರೆಯಬೇಡಿ. ಅಧಿಕೃತ ಆಪ್ ತೆರೆಯಿರಿ ಅಥವಾ ಸಂಸ್ಥೆಯ ನಿಜವಾದ ವಿಳಾಸವನ್ನು ನೀವೇ ಟೈಪ್ ಮಾಡಿ.","ನೋಂದಾಯಿತ ಡೊಮೇನ್ ಅನ್ನು .com ಅಥವಾ .in ಮೊದಲು ಇರುವ ಭಾಗ ಸೇರಿ ಓದಿ.","ಸಂದೇಶದ ಲಿಂಕ್ ನಂತರ OTP, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಕಾರ್ಡ್ ವಿವರ ಹಾಕಬೇಡಿ.","HTTPS ಅಥವಾ lock ಚಿಹ್ನೆ ಸೈಟ್ ನಿಜವೆಂದು ಸಾಬೀತು ಮಾಡುವುದಿಲ್ಲ."],"simple":"ಲಿಂಕ್ ತೆರೆಯಬೇಡಿ. ಅಧಿಕೃತ ಆಪ್ ತೆರೆಯಿರಿ. Lock ಚಿಹ್ನೆ ಸೈಟ್ ನಿಜವೆಂದು ಅರ್ಥವಲ್ಲ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"अनजाने संदेशों के लिंक नकली लॉगिन पेज तक पहुंचने का सबसे आम रास्ता हैं। दिखने वाला टेक्स्ट और असली डोमेन अलग हो सकते हैं, और छोटे लिंक मंजिल छिपाते हैं।","steps":["लिंक न खोलें। आधिकारिक ऐप खोलें या संस्था का असली पता खुद टाइप करें।","डोमेन को .com या .in से पहले वाले हिस्से सहित ध्यान से पढ़ें।","संदेश के लिंक के बाद OTP, पासवर्ड या कार्ड की जानकारी न डालें।","HTTPS या ताले का निशान साइट के असली होने का सबूत नहीं है।"],"simple":"लिंक न खोलें। आधिकारिक ऐप खोलें। ताले का निशान साइट के असली होने का मतलब नहीं है।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"banking","title":"A bank or KYC message says the account will be blocked","keywords":["bank","kyc","account blocked","account suspended","net banking","debit card","credit card","ifsc","aadhaar","update kyc","bank message"],"summary":"Banks do not ask you to update KYC or unblock an account through a link in an SMS, WhatsApp message or email. Urgency is used to stop you checking.","steps":["Open your bank's official app or visit a branch; do not use the link in the message.","Call the number on the back of your card, not the number in the message.","Never share your card number, CVV, PIN, OTP or net-banking password.","Report the message to your bank and at cybercrime.gov.in."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["otp","phishing","upi"],"example":"A message says 'Dear customer, your KYC expires today, click here or the account will be frozen'. The link opens a page that asks for net-banking credentials.","prevention":["Check your account in the bank's official app before believing any warning.","Call the bank using the number on your card or passbook.","Do not forward Aadhaar, PAN or card photos to anyone who contacts you first.","Remember that real banks never ask for an OTP over a call."],"simple":"A real bank does not send a link to unblock your account. Open the bank app or go to a branch.","why":"KYC and account-blocking stories create panic. The link leads to a credential page, and the details you type are used to take over the account.","actions":[{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"},{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ನಿಜವಾದ ಬ್ಯಾಂಕ್ SMS, WhatsApp ಅಥವಾ ಇಮೇಲ್‌ನಲ್ಲಿನ ಲಿಂಕ್ ಮೂಲಕ KYC ಅಪ್‌ಡೇಟ್ ಅಥವಾ ಖಾತೆ ತೆರೆಯಲು ಹೇಳುವುದಿಲ್ಲ. ತುರ್ತು ಎಂದು ಹೇಳಿ ನೀವು ಪರಿಶೀಲಿಸುವುದನ್ನು ತಡೆಯುತ್ತಾರೆ.","steps":["ಬ್ಯಾಂಕ್‌ನ ಅಧಿಕೃತ ಆಪ್ ತೆರೆಯಿರಿ ಅಥವಾ ಶಾಖೆಗೆ ಹೋಗಿ; ಸಂದೇಶದ ಲಿಂಕ್ ಬಳಸಬೇಡಿ.","ಸಂದೇಶದಲ್ಲಿನ ಸಂಖ್ಯೆಗೆ ಅಲ್ಲ, ಕಾರ್ಡ್ ಹಿಂದಿನ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಿ.","ಕಾರ್ಡ್ ಸಂಖ್ಯೆ, CVV, PIN, OTP ಅಥವಾ ನೆಟ್ ಬ್ಯಾಂಕಿಂಗ್ ಪಾಸ್‌ವರ್ಡ್ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.","ಸಂದೇಶವನ್ನು ಬ್ಯಾಂಕ್ ಮತ್ತು cybercrime.gov.in ಗೆ ವರದಿ ಮಾಡಿ."],"simple":"ನಿಜವಾದ ಬ್ಯಾಂಕ್ ಖಾತೆ ತೆರೆಯಲು ಲಿಂಕ್ ಕಳುಹಿಸುವುದಿಲ್ಲ. ಬ್ಯಾಂಕ್ ಆಪ್ ತೆರೆಯಿರಿ ಅಥವಾ ಶಾಖೆಗೆ ಹೋಗಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"असली बैंक SMS, WhatsApp या ईमेल के लिंक से KYC अपडेट या खाता खोलने को नहीं कहता। तुरंत करने का दबाव इसलिए बनाया जाता है ताकि आप जांच न कर सकें।","steps":["बैंक का आधिकारिक ऐप खोलें या शाखा जाएं; संदेश का लिंक इस्तेमाल न करें।","संदेश में दिए नंबर पर नहीं, कार्ड के पीछे लिखे नंबर पर कॉल करें।","कार्ड नंबर, CVV, PIN, OTP या नेट बैंकिंग पासवर्ड साझा न करें।","संदेश की शिकायत बैंक और cybercrime.gov.in पर करें।"],"simple":"असली बैंक खाता खोलने के लिए लिंक नहीं भेजता। बैंक ऐप खोलें या शाखा जाएं।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"digital_arrest","title":"A caller claims to be police, CBI or customs and demands money","keywords":["digital arrest","police","cbi","customs","arrest","warrant","narcotics","money laundering","video call","court notice","government officer"],"summary":"There is no real 'digital arrest'. Police and government agencies do not conduct investigations over a video call, demand secrecy from your family, or ask you to transfer money to a government account.","steps":["Disconnect the call. Do not stay on the video call.","Do not transfer money or share bank details, Aadhaar, PAN or passwords.","Tell a family member or friend immediately; isolation is part of the fraud.","Verify any notice through the official website of the named agency, then report at cybercrime.gov.in or call 1930."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["banking","phishing","reporting"],"example":"A caller in a police uniform appears on a video call and says a parcel in your name contained drugs. They demand a 'verification deposit' and warn you not to tell anyone.","prevention":["No agency arrests or clears you over a video call or a messaging app.","Never keep such a call secret from your family; secrecy is the fraud's main tool.","Do not send money to a 'government account' or share screen access.","Verify the officer and case only through the agency's official number or website."],"simple":"There is no digital arrest. Police do not demand money on a video call. Hang up and tell someone.","why":"The fraud works through fear and isolation. A fake uniform, a fake notice and a threat of arrest stop the victim from checking the story with family or the real agency.","actions":[{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"},{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ನಿಜವಾದ digital arrest ಇಲ್ಲ. ಪೊಲೀಸ್ ಅಥವಾ ಸರ್ಕಾರಿ ಸಂಸ್ಥೆಗಳು ವೀಡಿಯೊ ಕರೆಯಲ್ಲಿ ತನಿಖೆ ಮಾಡುವುದಿಲ್ಲ, ಕುಟುಂಬದಿಂದ ರಹಸ್ಯ ಕೇಳುವುದಿಲ್ಲ, ಅಥವಾ ಸರ್ಕಾರಿ ಖಾತೆಗೆ ಹಣ ಕಳುಹಿಸಲು ಹೇಳುವುದಿಲ್ಲ.","steps":["ಕರೆ ಕಡಿತಗೊಳಿಸಿ. ವೀಡಿಯೊ ಕರೆಯಲ್ಲಿ ಇರಬೇಡಿ.","ಹಣ ಕಳುಹಿಸಬೇಡಿ; ಬ್ಯಾಂಕ್ ವಿವರ, ಆಧಾರ್, PAN ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.","ತಕ್ಷಣ ಕುಟುಂಬದವರಿಗೆ ಅಥವಾ ಸ್ನೇಹಿತರಿಗೆ ಹೇಳಿ; ಒಂಟಿತನವೇ ಮೋಸದ ಭಾಗ.","ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ, ನಂತರ cybercrime.gov.in ಗೆ ವರದಿ ಮಾಡಿ ಅಥವಾ 1930 ಗೆ ಕರೆ ಮಾಡಿ."],"simple":"Digital arrest ಇಲ್ಲ. ಪೊಲೀಸ್ ವೀಡಿಯೊ ಕರೆಯಲ್ಲಿ ಹಣ ಕೇಳುವುದಿಲ್ಲ. ಕರೆ ಕಡಿತಗೊಳಿಸಿ, ಯಾರಿಗಾದರೂ ಹೇಳಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"डिजिटल अरेस्ट जैसी कोई असली प्रक्रिया नहीं है। पुलिस या सरकारी एजेंसी वीडियो कॉल पर जांच नहीं करती, परिवार से गोपनीयता नहीं मांगती और सरकारी खाते में पैसा नहीं मंगाती।","steps":["कॉल काट दें। वीडियो कॉल पर न रहें।","पैसा न भेजें; बैंक विवरण, आधार, PAN या पासवर्ड साझा न करें।","तुरंत परिवार या दोस्त को बताएं; अकेलापन इस धोखे का हिस्सा है।","आधिकारिक वेबसाइट पर पुष्टि करें, फिर cybercrime.gov.in पर शिकायत करें या 1930 पर कॉल करें।"],"simple":"डिजिटल अरेस्ट नहीं होता। पुलिस वीडियो कॉल पर पैसा नहीं मांगती। कॉल काटें और किसी को बताएं।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"job","title":"A work-from-home or task job asks for a fee","keywords":["job","work from home","part time","task","telegram","registration fee","joining fee","data entry","daily payout","like and earn","job offer"],"summary":"Genuine employers do not ask candidates to pay a registration, training or deposit fee. Task-based 'like and earn' schemes often begin with small payouts to build trust, then demand larger deposits.","steps":["Do not pay any joining, registration, training or deposit fee.","Do not move the conversation to Telegram or WhatsApp at a stranger's request.","Check the company's official careers page and registered address independently.","Stop sending money if a task asks you to 'top up' or 'unlock' a payout; report it."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["investment","phishing","lottery"],"example":"A recruiter pays you 150 rupees for liking videos, then asks you to deposit 5,000 rupees for a 'premium task' that promises a much larger return. The withdrawal then gets blocked.","prevention":["Apply through the company's own careers page, not a forwarded message.","Never pay to get a job, training, uniform or laptop.","Be wary of interviews conducted only on Telegram or WhatsApp.","Check the company's registration and talk to a person you can verify independently."],"simple":"A real job pays you; it does not ask you to pay first. Stop as soon as a task needs a deposit.","why":"Small early payouts are bait. Once trust is built, the 'tasks' require deposits, and the platform invents fees or blocks withdrawals so the money cannot be recovered.","actions":[{"label":"Scan a WhatsApp message","href":"/scan?group=messages&mode=whatsapp","kind":"internal"},{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ನಿಜವಾದ ಉದ್ಯೋಗದಾತರು ನೋಂದಣಿ, ತರಬೇತಿ ಅಥವಾ ಠೇವಣಿ ಶುಲ್ಕ ಕೇಳುವುದಿಲ್ಲ. Like and earn ಕೆಲಸಗಳು ಸಣ್ಣ ಪಾವತಿಯಿಂದ ನಂಬಿಕೆ ಗಳಿಸಿ, ನಂತರ ದೊಡ್ಡ ಠೇವಣಿ ಕೇಳುತ್ತವೆ.","steps":["ಯಾವುದೇ joining, registration, training ಅಥವಾ deposit ಶುಲ್ಕ ಕೊಡಬೇಡಿ.","ಅಪರಿಚಿತರ ಕೋರಿಕೆಯಂತೆ Telegram ಅಥವಾ WhatsApp ಗೆ ಹೋಗಬೇಡಿ.","ಕಂಪನಿಯ ಅಧಿಕೃತ careers ಪುಟ ಮತ್ತು ನೋಂದಾಯಿತ ವಿಳಾಸವನ್ನು ಸ್ವತಂತ್ರವಾಗಿ ಪರಿಶೀಲಿಸಿ.","Task top up ಅಥವಾ payout unlock ಕೇಳಿದರೆ ಹಣ ಕಳುಹಿಸುವುದನ್ನು ನಿಲ್ಲಿಸಿ, ವರದಿ ಮಾಡಿ."],"simple":"ನಿಜವಾದ ಕೆಲಸ ಹಣ ಕೊಡುತ್ತದೆ, ಮೊದಲು ಹಣ ಕೇಳುವುದಿಲ್ಲ. ಠೇವಣಿ ಕೇಳಿದಾಗ ನಿಲ್ಲಿಸಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"असली नियोक्ता रजिस्ट्रेशन, ट्रेनिंग या जमा फीस नहीं मांगते। Like and earn काम पहले छोटा भुगतान देकर भरोसा बनाते हैं, फिर बड़ी जमा मांगते हैं।","steps":["joining, registration, training या deposit की कोई फीस न दें।","अनजान के कहने पर Telegram या WhatsApp पर न जाएं।","कंपनी का आधिकारिक careers पेज और पंजीकृत पता खुद जांचें।","task में top up या payout unlock मांगे तो पैसा भेजना बंद करें और शिकायत करें।"],"simple":"असली नौकरी पैसा देती है, पहले पैसा नहीं मांगती। जमा मांगते ही रुक जाएं।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"investment","title":"An investment or trading offer promises guaranteed high returns","keywords":["investment","trading","crypto","forex","guaranteed return","double money","portfolio","signal group","stock tips","trading app"],"summary":"Guaranteed high returns do not exist. Fake trading apps and Telegram 'signal groups' often show invented profits and block withdrawals once you deposit more.","steps":["Do not invest through a link or app recommended in an unsolicited message.","Check whether the entity is registered with SEBI or the relevant regulator.","Never share your trading login, OTP or bank credentials with an adviser.","If withdrawals are blocked or a 'tax' is demanded before payout, stop and report."],"sources":[{"name":"SEBI investor education","url":"https://investor.sebi.gov.in/"},{"name":"RBI Sachet","url":"https://sachet.rbi.org.in/"},{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["job","phishing","lottery"],"example":"A WhatsApp group shows members earning 30% daily. The app displays a growing balance, but when you try to withdraw, support asks for a 20% 'tax' first.","prevention":["Verify the entity with SEBI or the relevant regulator before sending money.","Treat screenshots of profits as unverified; they are easy to fabricate.","Never let an adviser trade on your behalf or access your account.","Use only official exchange and broker apps you installed yourself."],"simple":"Nobody can guarantee high returns. A fake app can show profits that do not exist. Check the regulator first.","why":"The app is often a simulation controlled by the fraudster. Deposits are real, but the balance and profits are numbers on a screen, and withdrawals are blocked with invented fees.","actions":[{"label":"Check a link","href":"/scan?group=links&mode=url","kind":"internal"},{"label":"Scan a WhatsApp message","href":"/scan?group=messages&mode=whatsapp","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ಖಾತರಿಯಾದ ಹೆಚ್ಚಿನ ಲಾಭ ಇಲ್ಲ. ನಕಲಿ ಟ್ರೇಡಿಂಗ್ ಆಪ್ ಮತ್ತು Telegram signal group ಕಲ್ಪಿತ ಲಾಭ ತೋರಿಸಿ, ಹೆಚ್ಚು ಠೇವಣಿ ಮಾಡಿದ ನಂತರ withdrawal ತಡೆಯುತ್ತವೆ.","steps":["ಅನಿರೀಕ್ಷಿತ ಸಂದೇಶದ ಲಿಂಕ್ ಅಥವಾ ಆಪ್ ಮೂಲಕ ಹೂಡಿಕೆ ಮಾಡಬೇಡಿ.","ಸಂಸ್ಥೆ SEBI ಅಥವಾ ಸಂಬಂಧಿತ ನಿಯಂತ್ರಕದಲ್ಲಿ ನೋಂದಾಯಿತವೇ ಪರಿಶೀಲಿಸಿ.","ನಿಮ್ಮ trading login, OTP ಅಥವಾ ಬ್ಯಾಂಕ್ ವಿವರ ಸಲಹೆಗಾರರಿಗೆ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.","Withdrawal ತಡೆದರೆ ಅಥವಾ tax ಕೇಳಿದರೆ ನಿಲ್ಲಿಸಿ, ವರದಿ ಮಾಡಿ."],"simple":"ಯಾರೂ ಹೆಚ್ಚಿನ ಲಾಭ ಖಾತರಿ ಕೊಡಲಾರರು. ನಕಲಿ ಆಪ್ ಕಲ್ಪಿತ ಲಾಭ ತೋರಿಸಬಹುದು. ಮೊದಲು ನಿಯಂತ್ರಕರಲ್ಲಿ ಪರಿಶೀಲಿಸಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"गारंटीड ऊंचा रिटर्न नहीं होता। नकली ट्रेडिंग ऐप और Telegram signal group बनावटी मुनाफा दिखाते हैं और ज्यादा जमा के बाद निकासी रोक देते हैं।","steps":["अनजाने संदेश के लिंक या ऐप से निवेश न करें।","संस्था SEBI या संबंधित नियामक के पास पंजीकृत है या नहीं जांचें।","अपना trading login, OTP या बैंक विवरण किसी सलाहकार से साझा न करें।","निकासी रुके या tax मांगे तो रुकें और शिकायत करें।"],"simple":"कोई ऊंचे मुनाफे की गारंटी नहीं दे सकता। नकली ऐप बनावटी मुनाफा दिखा सकता है। पहले नियामक से जांचें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"lottery","title":"You won a lottery or prize you never entered","keywords":["lottery","prize","winner","won","lucky draw","jackpot","reward","cash prize","you have won","claim prize","won money","win money","prize money"],"summary":"A genuine prize does not require a processing fee, registration fee, tax payment, OTP or bank details before it is released. Unexpected winnings are a standard advance-fee fraud.","steps":["Do not pay any processing fee, registration fee, tax or courier charge to receive a prize.","Do not share bank details or an OTP.","Verify the claim only through the organiser's official website, not the contact in the message.","Delete and report the message."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["phishing","job","upi"],"example":"A message says you won 25 lakh rupees in a draw you never entered and asks for a 5,000 rupee 'GST payment' before the prize is transferred.","prevention":["Ask yourself whether you actually entered the draw.","Never pay a fee, tax or courier charge to claim a prize.","Verify the organiser through an official website you type yourself.","Do not share bank details, Aadhaar or an OTP with the 'claims agent'."],"simple":"A real prize never asks you to pay first. Do not send money or bank details.","why":"The prize does not exist. Each fee leads to another request, and the bank details or OTP can also be used to take money from your account.","actions":[{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"},{"label":"Scan a WhatsApp message","href":"/scan?group=messages&mode=whatsapp","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ನಿಜವಾದ ಬಹುಮಾನ ಬಿಡುಗಡೆಗೆ ಮೊದಲು processing fee, tax, OTP ಅಥವಾ ಬ್ಯಾಂಕ್ ವಿವರ ಕೇಳುವುದಿಲ್ಲ. ಅನಿರೀಕ್ಷಿತ ಗೆಲುವು ಸಾಮಾನ್ಯ advance-fee ಮೋಸ.","steps":["ಬಹುಮಾನ ಪಡೆಯಲು processing fee, tax ಅಥವಾ courier ಶುಲ್ಕ ಕೊಡಬೇಡಿ.","ಬ್ಯಾಂಕ್ ವಿವರ ಅಥವಾ OTP ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.","ಸಂದೇಶದ ಸಂಪರ್ಕವಲ್ಲ, ಆಯೋಜಕರ ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಮಾತ್ರ ಪರಿಶೀಲಿಸಿ.","ಸಂದೇಶ ಅಳಿಸಿ, ವರದಿ ಮಾಡಿ."],"simple":"ನಿಜವಾದ ಬಹುಮಾನ ಮೊದಲು ಹಣ ಕೇಳುವುದಿಲ್ಲ. ಹಣ ಅಥವಾ ಬ್ಯಾಂಕ್ ವಿವರ ಕಳುಹಿಸಬೇಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"असली इनाम देने से पहले processing fee, tax, OTP या बैंक विवरण नहीं मांगा जाता। अचानक मिली जीत आम advance-fee धोखा है।","steps":["इनाम पाने के लिए processing fee, tax या courier शुल्क न दें।","बैंक विवरण या OTP साझा न करें।","संदेश में दिए संपर्क से नहीं, आयोजक की आधिकारिक वेबसाइट से पुष्टि करें।","संदेश हटाएं और शिकायत करें।"],"simple":"असली इनाम पहले पैसा नहीं मांगता। पैसा या बैंक विवरण न भेजें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"parcel","title":"A delivery or parcel message asks for a fee or address","keywords":["parcel","courier","delivery","shipment","india post","speed post","customs duty","redelivery fee","address confirmation"],"summary":"Delivery scams copy real courier branding and claim a parcel is held, failed or needs a small fee. The link usually leads to a credential or payment page.","steps":["Track the parcel only in the courier's official app or website using a reference you already have.","Do not pay a 'customs duty' or 'redelivery fee' through a link in a message.","Do not enter your address, card or OTP on a page reached from the message.","Report the message and the sender to the courier and at cybercrime.gov.in."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["phishing","banking","otp"],"example":"An SMS says a parcel is held at customs and asks for 25 rupees. The payment page collects card number, expiry and CVV, then the card is used for larger purchases.","prevention":["Use the tracking link in the courier's official app, not one from an SMS.","Check whether you are actually expecting a parcel from that courier.","Never enter card or OTP details to pay a small delivery fee.","Report the sender to the courier and at cybercrime.gov.in."],"simple":"Check the parcel in the courier's official app. Do not pay through a link in a message.","why":"The small fee is bait. The page is built to capture card and OTP details, which are then used for bigger transactions.","actions":[{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"},{"label":"Check a link","href":"/scan?group=links&mode=url","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"Delivery ಮೋಸಗಳು ನಿಜವಾದ courier ಬ್ರ್ಯಾಂಡ್ ನಕಲಿಸಿ parcel ತಡೆಹಿಡಿಯಲಾಗಿದೆ, ವಿಫಲವಾಗಿದೆ ಅಥವಾ ಸಣ್ಣ ಶುಲ್ಕ ಬೇಕು ಎಂದು ಹೇಳುತ್ತವೆ. ಲಿಂಕ್ ಸಾಮಾನ್ಯವಾಗಿ credential ಅಥವಾ payment ಪುಟಕ್ಕೆ ಕರೆದೊಯ್ಯುತ್ತದೆ.","steps":["ನಿಮಗೆ ಈಗಾಗಲೇ ಇರುವ reference ಬಳಸಿ courier ನ ಅಧಿಕೃತ ಆಪ್ ಅಥವಾ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಮಾತ್ರ track ಮಾಡಿ.","ಸಂದೇಶದ ಲಿಂಕ್‌ನಿಂದ customs duty ಅಥವಾ redelivery fee ಪಾವತಿಸಬೇಡಿ.","ಸಂದೇಶದಿಂದ ತೆರೆದ ಪುಟದಲ್ಲಿ ವಿಳಾಸ, ಕಾರ್ಡ್ ಅಥವಾ OTP ಹಾಕಬೇಡಿ.","ಸಂದೇಶ ಮತ್ತು ಕಳುಹಿಸಿದವರನ್ನು courier ಮತ್ತು cybercrime.gov.in ಗೆ ವರದಿ ಮಾಡಿ."],"simple":"Courier ನ ಅಧಿಕೃತ ಆಪ್‌ನಲ್ಲಿ parcel ನೋಡಿ. ಸಂದೇಶದ ಲಿಂಕ್‌ನಿಂದ ಹಣ ಪಾವತಿಸಬೇಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"Delivery धोखे असली courier की ब्रांडिंग नकल करके कहते हैं कि parcel रुका है, fail हुआ है या छोटी फीस चाहिए। लिंक आमतौर पर credential या payment पेज पर ले जाता है।","steps":["पहले से मौजूद reference से courier के आधिकारिक ऐप या वेबसाइट पर track करें।","संदेश के लिंक से customs duty या redelivery fee न दें।","संदेश से खुले पेज पर पता, कार्ड या OTP न डालें।","संदेश और भेजने वाले की शिकायत courier और cybercrime.gov.in पर करें।"],"simple":"Courier के आधिकारिक ऐप में parcel देखें। संदेश के लिंक से पैसा न दें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"account_hacked","title":"My account or phone has been taken over","keywords":["hacked","account hacked","sim swap","lost phone","unauthorised","unknown transaction","email hacked","instagram hacked","account compromise","someone logged in"],"summary":"Act quickly. Preserve evidence, regain control through official recovery channels and tell your bank if money or payment access may be affected.","steps":["If money moved, call 1930 and your bank immediately; ask them to freeze the account or card.","Change passwords from a different, trusted device and enable two-factor authentication.","For a SIM problem, contact your mobile operator and ask about a SIM-swap block.","Keep screenshots, transaction IDs, phone numbers and timestamps for the complaint."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["otp","reporting","password"],"example":"You stop receiving calls and messages, then see a bank alert for a transfer you did not make. Someone may have ported or cloned your SIM.","prevention":["Use a unique password and two-factor authentication on your main accounts.","Set a SIM PIN and ask your operator about port-out protection.","Review active sessions and connected apps regularly.","Never share codes or install remote-access apps for unknown callers."],"simple":"Change your password from another device, tell your bank, and call 1930 if money moved.","why":"The first minutes matter. Attackers try to change recovery details and move money quickly, so freezing access and preserving evidence early limits the damage.","actions":[{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"},{"label":"Report at cybercrime.gov.in","href":"https://cybercrime.gov.in/","kind":"external"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ಬೇಗ ಕ್ರಮ ತೆಗೆದುಕೊಳ್ಳಿ. ಸಾಕ್ಷ್ಯ ಉಳಿಸಿ, ಅಧಿಕೃತ recovery ಮಾರ್ಗದಲ್ಲಿ ಖಾತೆ ಮರಳಿ ಪಡೆಯಿರಿ, ಹಣ ಅಥವಾ payment ಪ್ರಭಾವಿತವಾದರೆ ಬ್ಯಾಂಕಿಗೆ ತಿಳಿಸಿ.","steps":["ಹಣ ಹೋದರೆ ತಕ್ಷಣ 1930 ಮತ್ತು ಬ್ಯಾಂಕಿಗೆ ಕರೆ ಮಾಡಿ; ಖಾತೆ ಅಥವಾ ಕಾರ್ಡ್ freeze ಮಾಡಲು ಹೇಳಿ.","ಬೇರೆ ನಂಬಿಕೆಯ ಸಾಧನದಿಂದ ಪಾಸ್‌ವರ್ಡ್ ಬದಲಿಸಿ, two-factor authentication ಆನ್ ಮಾಡಿ.","SIM ಸಮಸ್ಯೆ ಇದ್ದರೆ ಮೊಬೈಲ್ ಆಪರೇಟರ್‌ಗೆ ಕರೆ ಮಾಡಿ, SIM-swap block ಕೇಳಿ.","ದೂರಿಗಾಗಿ screenshot, transaction ID, ಫೋನ್ ಸಂಖ್ಯೆ ಮತ್ತು ಸಮಯ ಉಳಿಸಿ."],"simple":"ಬೇರೆ ಸಾಧನದಿಂದ ಪಾಸ್‌ವರ್ಡ್ ಬದಲಿಸಿ, ಬ್ಯಾಂಕಿಗೆ ಹೇಳಿ, ಹಣ ಹೋದರೆ 1930 ಗೆ ಕರೆ ಮಾಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"तुरंत कार्रवाई करें। सबूत संभालें, आधिकारिक recovery माध्यम से खाता वापस पाएं, और पैसा या payment प्रभावित हो तो बैंक को बताएं।","steps":["पैसा गया हो तो तुरंत 1930 और बैंक को कॉल करें; खाता या कार्ड freeze कराएं।","किसी भरोसेमंद दूसरे डिवाइस से पासवर्ड बदलें और two-factor authentication चालू करें।","SIM की समस्या हो तो मोबाइल ऑपरेटर को कॉल करें और SIM-swap block मांगें।","शिकायत के लिए screenshot, transaction ID, फोन नंबर और समय संभालें।"],"simple":"दूसरे डिवाइस से पासवर्ड बदलें, बैंक को बताएं, और पैसा गया हो तो 1930 पर कॉल करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"sextortion","title":"Someone threatens to share private images or chats","keywords":["sextortion","private photo","private video","video call recording","blackmail","nude","screenshot threat","share my photos","morphed photo"],"summary":"Do not pay and do not send more images. Payment usually increases the demands. This is a crime and official reporting channels exist.","steps":["Stop responding and do not pay any money.","Save evidence (profile URL, messages, payment details) without re-sharing the private image.","Report and seek help through cybercrime.gov.in or call 1930.","Tell someone you trust; you are not responsible for the blackmail."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["reporting","social_engineering"],"example":"A video call ends with a recording of you, and the caller threatens to send it to your contacts unless you pay. Paying is followed by another demand.","prevention":["Do not accept video calls from strangers or move to private apps at their request.","Cover your camera and check which app has camera permission.","Never send private images to someone you have not met in person.","Report and block immediately; do not negotiate."],"simple":"Do not pay. Save the messages, block the person, and report at cybercrime.gov.in or call 1930.","why":"Blackmailers rely on shame and isolation. Paying proves you will pay again, while reporting and telling someone you trust removes their main leverage.","actions":[{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"},{"label":"Report at cybercrime.gov.in","href":"https://cybercrime.gov.in/","kind":"external"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ಹಣ ಕೊಡಬೇಡಿ, ಹೆಚ್ಚು ಚಿತ್ರ ಕಳುಹಿಸಬೇಡಿ. ಪಾವತಿ ಸಾಮಾನ್ಯವಾಗಿ ಬೇಡಿಕೆ ಹೆಚ್ಚಿಸುತ್ತದೆ. ಇದು ಅಪರಾಧ ಮತ್ತು ಅಧಿಕೃತ ವರದಿ ಮಾರ್ಗ ಇದೆ.","steps":["ಪ್ರತಿಕ್ರಿಯೆ ನಿಲ್ಲಿಸಿ, ಹಣ ಕೊಡಬೇಡಿ.","ಖಾಸಗಿ ಚಿತ್ರ ಮತ್ತೆ ಹಂಚದೆ ಸಾಕ್ಷ್ಯ (profile URL, ಸಂದೇಶ, payment ವಿವರ) ಉಳಿಸಿ.","cybercrime.gov.in ಮೂಲಕ ವರದಿ ಮಾಡಿ ಅಥವಾ 1930 ಗೆ ಕರೆ ಮಾಡಿ.","ನೀವು ನಂಬುವವರಿಗೆ ಹೇಳಿ; ಬ್ಲ್ಯಾಕ್‌ಮೇಲ್‌ಗೆ ನೀವು ಕಾರಣರಲ್ಲ."],"simple":"ಹಣ ಕೊಡಬೇಡಿ. ಸಂದೇಶ ಉಳಿಸಿ, block ಮಾಡಿ, cybercrime.gov.in ಅಥವಾ 1930 ಗೆ ವರದಿ ಮಾಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"पैसा न दें और और तस्वीरें न भेजें। भुगतान आमतौर पर मांग बढ़ाता है। यह अपराध है और आधिकारिक शिकायत का रास्ता मौजूद है।","steps":["जवाब देना बंद करें और पैसा न दें।","निजी तस्वीर दोबारा साझा किए बिना सबूत (profile URL, संदेश, payment विवरण) संभालें।","cybercrime.gov.in पर शिकायत करें या 1930 पर कॉल करें।","किसी भरोसेमंद को बताएं; ब्लैकमेल के लिए आप जिम्मेदार नहीं हैं।"],"simple":"पैसा न दें। संदेश संभालें, block करें, cybercrime.gov.in या 1930 पर शिकायत करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"reporting","title":"How and where do I report cyber fraud in India?","keywords":["report","complaint","1930","helpline","cybercrime","fraud","money lost","where to report","file complaint"],"summary":"Report early. For money already lost, call the national helpline 1930 first, then file a complaint online with the National Cyber Crime Reporting Portal and inform your bank.","steps":["Call 1930 immediately if money has left your account.","File a complaint at https://cybercrime.gov.in/ and keep the acknowledgement number.","Inform your bank and request a freeze or transaction dispute.","Keep screenshots, transaction references, phone numbers and the exact timeline."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["account_hacked","upi","banking"],"example":"You approve a fake UPI request and 8,000 rupees leaves your account. Call 1930, tell the bank, and file the portal complaint with the transaction ID and the caller's number.","prevention":["Save 1930 and cybercrime.gov.in before an incident so you do not search under pressure.","Keep a note of the exact times and transaction references.","Do not delete the fraudulent messages; they are evidence.","Never pay a 'recovery agent' who promises to get your money back."],"simple":"Call 1930 if money is gone, then file at cybercrime.gov.in and tell your bank. Keep screenshots.","why":"Early reporting lets the bank and authorities try to freeze the receiving account. A clear timeline and transaction ID make the complaint actionable.","actions":[{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"},{"label":"Report at cybercrime.gov.in","href":"https://cybercrime.gov.in/","kind":"external"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ಬೇಗ ವರದಿ ಮಾಡಿ. ಹಣ ಹೋಗಿದ್ದರೆ ಮೊದಲು ರಾಷ್ಟ್ರೀಯ ಸಹಾಯವಾಣಿ 1930 ಗೆ ಕರೆ ಮಾಡಿ, ನಂತರ National Cyber Crime Reporting Portal ನಲ್ಲಿ ದೂರು ದಾಖಲಿಸಿ ಮತ್ತು ಬ್ಯಾಂಕಿಗೆ ತಿಳಿಸಿ.","steps":["ಹಣ ಹೋದರೆ ತಕ್ಷಣ 1930 ಗೆ ಕರೆ ಮಾಡಿ.","https://cybercrime.gov.in/ ನಲ್ಲಿ ದೂರು ದಾಖಲಿಸಿ, acknowledgement ಸಂಖ್ಯೆ ಉಳಿಸಿ.","ಬ್ಯಾಂಕಿಗೆ ತಿಳಿಸಿ, freeze ಅಥವಾ transaction dispute ಕೇಳಿ.","Screenshot, transaction reference, ಫೋನ್ ಸಂಖ್ಯೆ ಮತ್ತು ನಿಖರ ಸಮಯ ಉಳಿಸಿ."],"simple":"ಹಣ ಹೋದರೆ 1930 ಗೆ ಕರೆ ಮಾಡಿ, cybercrime.gov.in ನಲ್ಲಿ ದೂರು ದಾಖಲಿಸಿ, ಬ್ಯಾಂಕಿಗೆ ಹೇಳಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"जल्दी शिकायत करें। पैसा गया हो तो पहले राष्ट्रीय हेल्पलाइन 1930 पर कॉल करें, फिर National Cyber Crime Reporting Portal पर शिकायत दर्ज करें और बैंक को बताएं।","steps":["पैसा गया हो तो तुरंत 1930 पर कॉल करें।","https://cybercrime.gov.in/ पर शिकायत दर्ज करें और acknowledgement नंबर संभालें।","बैंक को बताएं और freeze या transaction dispute मांगें।","Screenshot, transaction reference, फोन नंबर और सही समय संभालें।"],"simple":"पैसा गया हो तो 1930 पर कॉल करें, cybercrime.gov.in पर शिकायत करें, बैंक को बताएं।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"money_lost","title":"Money has already left my account","keywords":["lost money","money lost","money gone","money deducted","amount debited","fraud transaction","unauthorised transaction","unauthorized transaction","scammed money","i paid a scammer"],"summary":"Treat this as urgent. Call 1930 and your bank now, before reporting online. Early action gives the bank a chance to freeze the receiving account.","steps":["Call 1930 immediately and note the complaint or reference number.","Call your bank's fraud desk and ask them to freeze the card or account and dispute the transaction.","File a complaint at https://cybercrime.gov.in/ with the transaction ID, amount and time.","Keep screenshots, receipts, caller numbers and messages. Do not pay anyone who promises recovery."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["reporting","upi","account_hacked"],"example":"A fake support agent talks you into a transfer. Within minutes you can call 1930, ask the bank to freeze the account, and file the portal complaint with the UTR number.","prevention":["Act in the first hour; delayed reports are much harder to recover.","Never pay a 'recovery agent' or share your OTP with one.","Ask the bank to block cards and reset net-banking access if credentials were shared.","Record the exact timeline while it is fresh."],"simple":"Call 1930 now, tell your bank, then file at cybercrime.gov.in. Keep every receipt and message.","why":"Fraudsters move money through several accounts quickly. A fast helpline call and bank freeze can catch a transfer before it is withdrawn.","actions":[{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"},{"label":"Report at cybercrime.gov.in","href":"https://cybercrime.gov.in/","kind":"external"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ಇದನ್ನು ತುರ್ತು ಎಂದು ಪರಿಗಣಿಸಿ. ಈಗಲೇ 1930 ಮತ್ತು ನಿಮ್ಮ ಬ್ಯಾಂಕಿಗೆ ಕರೆ ಮಾಡಿ, ನಂತರ ಆನ್‌ಲೈನ್ ದೂರು ದಾಖಲಿಸಿ. ಬೇಗ ಕ್ರಮ ತೆಗೆದುಕೊಂಡರೆ ಸ್ವೀಕರಿಸುವ ಖಾತೆ freeze ಆಗುವ ಸಾಧ್ಯತೆ ಇರುತ್ತದೆ.","steps":["ತಕ್ಷಣ 1930 ಗೆ ಕರೆ ಮಾಡಿ, ದೂರು ಅಥವಾ reference ಸಂಖ್ಯೆ ಬರೆದಿಟ್ಟುಕೊಳ್ಳಿ.","ಬ್ಯಾಂಕ್ fraud desk ಗೆ ಕರೆ ಮಾಡಿ, ಕಾರ್ಡ್ ಅಥವಾ ಖಾತೆ freeze ಮತ್ತು transaction dispute ಕೇಳಿ.","transaction ID, ಮೊತ್ತ ಮತ್ತು ಸಮಯದೊಂದಿಗೆ https://cybercrime.gov.in/ ನಲ್ಲಿ ದೂರು ದಾಖಲಿಸಿ.","Screenshot, ರಶೀದಿ, ಕರೆ ಮಾಡಿದ ಸಂಖ್ಯೆ ಮತ್ತು ಸಂದೇಶ ಉಳಿಸಿ. ಹಣ ಮರಳಿಸುತ್ತೇನೆ ಎನ್ನುವವರಿಗೆ ಪಾವತಿಸಬೇಡಿ."],"simple":"ಈಗಲೇ 1930 ಗೆ ಕರೆ ಮಾಡಿ, ಬ್ಯಾಂಕಿಗೆ ಹೇಳಿ, cybercrime.gov.in ನಲ್ಲಿ ದೂರು ದಾಖಲಿಸಿ. ಎಲ್ಲಾ ಸಾಕ್ಷ್ಯ ಉಳಿಸಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"इसे तुरंत संभालें। अभी 1930 और अपने बैंक को कॉल करें, फिर ऑनलाइन शिकायत दर्ज करें। जल्दी कार्रवाई से पैसा लेने वाला खाता freeze हो सकता है।","steps":["तुरंत 1930 पर कॉल करें और शिकायत या reference नंबर नोट करें।","बैंक के fraud desk को कॉल करें और कार्ड या खाता freeze तथा transaction dispute मांगें।","transaction ID, राशि और समय के साथ https://cybercrime.gov.in/ पर शिकायत दर्ज करें।","Screenshot, रसीद, कॉलर नंबर और संदेश संभालें। पैसा वापस दिलाने का दावा करने वाले को भुगतान न करें।"],"simple":"अभी 1930 पर कॉल करें, बैंक को बताएं, cybercrime.gov.in पर शिकायत करें और सबूत संभालें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"suspicious_message","title":"A message looks suspicious and I am not sure what to do","keywords":["suspicious message","strange message","weird message","unknown message","unexpected message","got a message","received a message","is this a scam","scam message","message looks suspicious","doubtful message","someone messaged me"],"summary":"Do not reply, tap links or send money. Check the sender through a channel you already trust, and treat urgency, prizes and payment requests as warning signs.","steps":["Stop engaging. Do not reply, call back or open attachments.","Check the organisation through its official app or a number you find yourself.","Never share an OTP, PIN, password, card number or Aadhaar details.","Save the message, then report and block the sender."],"sources":[{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["whatsapp_scam","sms_phishing","phishing","reporting"],"example":"An unknown number says your account will be closed unless you confirm details today. The sender is not your bank, and the link goes to an unrelated domain.","prevention":["Judge the request, not the logo: urgency plus payment or credentials is a scam pattern.","Verify through an official app or printed number, never through the message.","Do not forward the message to friends before removing your personal details.","Report and block; do not argue with the sender."],"simple":"Do not reply or click. Check with the real organisation using its official app, then report and block.","why":"Most message scams rely on a quick reaction. Pausing to verify through a separate, trusted channel breaks the fraud before money or credentials are shared.","actions":[{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"},{"label":"Scan a WhatsApp message","href":"/scan?group=messages&mode=whatsapp","kind":"internal"},{"label":"Scan a screenshot","href":"/scan?group=images&mode=screenshot","kind":"internal"}],"quickReplies":["It was on WhatsApp","It was an SMS","It was an email","What should I do?"],"locales":{"kn":{"summary":"ಉತ್ತರಿಸಬೇಡಿ, ಲಿಂಕ್ ಒತ್ತಬೇಡಿ, ಹಣ ಕಳುಹಿಸಬೇಡಿ. ನೀವು ಈಗಾಗಲೇ ನಂಬುವ ಮಾರ್ಗದಲ್ಲಿ ಕಳುಹಿಸಿದವರನ್ನು ಪರಿಶೀಲಿಸಿ; ತುರ್ತು, ಬಹುಮಾನ ಮತ್ತು ಹಣದ ಕೋರಿಕೆಗಳನ್ನು ಎಚ್ಚರಿಕೆ ಸಂಕೇತ ಎಂದು ಪರಿಗಣಿಸಿ.","steps":["ಸಂಭಾಷಣೆ ನಿಲ್ಲಿಸಿ. ಉತ್ತರಿಸಬೇಡಿ, ಕರೆ ಮಾಡಬೇಡಿ, attachment ತೆರೆಯಬೇಡಿ.","ಸಂಸ್ಥೆಯನ್ನು ಅಧಿಕೃತ ಆಪ್ ಅಥವಾ ನೀವೇ ಹುಡುಕಿದ ಸಂಖ್ಯೆಯ ಮೂಲಕ ಪರಿಶೀಲಿಸಿ.","OTP, PIN, ಪಾಸ್‌ವರ್ಡ್, ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಅಥವಾ ಆಧಾರ್ ವಿವರ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.","ಸಂದೇಶ ಉಳಿಸಿ, ನಂತರ ಕಳುಹಿಸಿದವರನ್ನು ವರದಿ ಮಾಡಿ ಮತ್ತು block ಮಾಡಿ."],"simple":"ಉತ್ತರಿಸಬೇಡಿ, ಲಿಂಕ್ ಒತ್ತಬೇಡಿ. ನಿಜವಾದ ಸಂಸ್ಥೆಯನ್ನು ಅಧಿಕೃತ ಆಪ್ ಮೂಲಕ ಪರಿಶೀಲಿಸಿ, ನಂತರ ವರದಿ ಮಾಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"जवाब न दें, लिंक न खोलें, पैसा न भेजें। जिस भरोसेमंद माध्यम से आप पहले से जानते हैं उससे भेजने वाले की पुष्टि करें; जल्दबाजी, इनाम और पैसे की मांग चेतावनी संकेत हैं।","steps":["बातचीत रोकें। जवाब न दें, कॉल न करें, attachment न खोलें।","संस्था की पुष्टि आधिकारिक ऐप या खुद खोजे नंबर से करें।","OTP, PIN, पासवर्ड, कार्ड नंबर या आधार विवरण साझा न करें।","संदेश संभालें, फिर भेजने वाले को report और block करें।"],"simple":"जवाब न दें, लिंक न खोलें। असली संस्था की पुष्टि आधिकारिक ऐप से करें, फिर शिकायत करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"whatsapp_scam","title":"A WhatsApp message, group or call looks like a scam","keywords":["whatsapp","whats app","whatsapp scam","whatsapp message","whatsapp call","unknown group","telegram group","forwarded message","wrong number message"],"summary":"WhatsApp scams use forwarded offers, fake support, investment groups and 'wrong number' chats. The app is genuine; the sender may not be. Verify outside WhatsApp and never share codes or money.","steps":["Do not reply to unknown numbers or join groups you did not expect.","Do not share the six-digit code that WhatsApp sends you; it transfers your account.","Turn on two-step verification in WhatsApp settings.","Report and block the sender, then report fraud at cybercrime.gov.in or call 1930."],"sources":[{"name":"WhatsApp security","url":"https://www.whatsapp.com/security/"},{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["suspicious_message","job","investment","otp"],"example":"A 'wrong number' starts a friendly chat, then invites you to an investment group with guaranteed profits. The app shows fake gains and blocks withdrawals.","prevention":["Enable two-step verification and review linked devices.","Never share the registration code, even with someone claiming to be WhatsApp support.","Leave groups that promise guaranteed returns or paid tasks.","Verify businesses through their official website, not a forwarded link."],"simple":"Do not share your WhatsApp code or money. Enable two-step verification, then report and block.","why":"A WhatsApp account is tied to your phone number. Whoever has the registration code can take over the account and message your contacts as you.","actions":[{"label":"Scan a WhatsApp message","href":"/scan?group=messages&mode=whatsapp","kind":"internal"},{"label":"WhatsApp setup help","href":"/download#whatsapp-setup-title","kind":"internal"}],"quickReplies":["It said I won money","It offered a work-from-home job","Give an example"],"locales":{"kn":{"summary":"WhatsApp ಮೋಸಗಳು forwarded offers, ನಕಲಿ support, investment group ಮತ್ತು wrong number ಚಾಟ್‌ಗಳನ್ನು ಬಳಸುತ್ತವೆ. ಆಪ್ ನಿಜವಾದರೂ ಕಳುಹಿಸಿದವರು ನಿಜವಲ್ಲ. WhatsApp ಹೊರಗೆ ಪರಿಶೀಲಿಸಿ, ಕೋಡ್ ಅಥವಾ ಹಣ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.","steps":["ಅನಿರೀಕ್ಷಿತ ಸಂಖ್ಯೆಗಳಿಗೆ ಉತ್ತರಿಸಬೇಡಿ, ನೀವು ನಿರೀಕ್ಷಿಸದ group ಗೆ ಸೇರಬೇಡಿ.","WhatsApp ಕಳುಹಿಸುವ ಆರು ಅಂಕಿಯ ಕೋಡ್ ಯಾರಿಗೂ ಹೇಳಬೇಡಿ; ಅದು ಖಾತೆ ವರ್ಗಾಯಿಸುತ್ತದೆ.","WhatsApp settings ನಲ್ಲಿ two-step verification ಆನ್ ಮಾಡಿ.","ಕಳುಹಿಸಿದವರನ್ನು ವರದಿ ಮಾಡಿ, block ಮಾಡಿ; ಮೋಸವಾದರೆ cybercrime.gov.in ಅಥವಾ 1930."],"simple":"WhatsApp ಕೋಡ್ ಅಥವಾ ಹಣ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. Two-step verification ಆನ್ ಮಾಡಿ, ವರದಿ ಮಾಡಿ, block ಮಾಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"WhatsApp धोखे forwarded offers, नकली support, investment group और wrong number चैट का इस्तेमाल करते हैं। ऐप असली है पर भेजने वाला नहीं। WhatsApp के बाहर पुष्टि करें, कोड या पैसा साझा न करें।","steps":["अनजान नंबरों को जवाब न दें और अनचाहे group में न जाएं।","WhatsApp का छह अंकों का कोड किसी को न बताएं; उससे खाता दूसरे के पास जाता है।","WhatsApp settings में two-step verification चालू करें।","भेजने वाले को report और block करें; धोखा हो तो cybercrime.gov.in या 1930।"],"simple":"WhatsApp कोड या पैसा साझा न करें। Two-step verification चालू करें, report और block करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"sms_phishing","title":"An SMS contains a link, a threat or a payment request","keywords":["sms","text message","sms scam","sms link","bulk sms","text scam","message on my phone","smishing"],"summary":"SMS is easy to spoof: the sender name can look like a bank even when the message is fake. Do not use links in unexpected texts; open the official app instead.","steps":["Do not tap the link or call the number in the SMS.","Open the organisation's official app or type its address yourself.","Forward the SMS to 1909 to report spam, and report fraud at cybercrime.gov.in.","If you already shared details, call your bank and 1930."],"sources":[{"name":"CERT-In","url":"https://www.cert-in.org.in/"},{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["phishing","banking","parcel","otp"],"example":"An SMS appears under the name of a bank and says the debit card is blocked. The link opens a lookalike page asking for card and OTP details.","prevention":["Treat sender names as unverified; they can be spoofed.","Do not install apps from links in SMS.","Report spam to 1909 and delete the message.","Check your account in the official bank app if you are worried."],"simple":"Do not tap links in unexpected SMS. Open the official app and report the message.","why":"SMS sender IDs are not a reliable proof of identity. Scammers rent or spoof them, so the same message can look exactly like a real bank alert.","actions":[{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"},{"label":"Check a link","href":"/scan?group=links&mode=url","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"SMS ಸುಲಭವಾಗಿ ನಕಲಿಸಬಹುದು: ನಕಲಿ ಸಂದೇಶವೂ ಬ್ಯಾಂಕ್‌ನ ಹೆಸರಿನಲ್ಲಿ ಕಾಣಬಹುದು. ಅನಿರೀಕ್ಷಿತ SMS ನಲ್ಲಿನ ಲಿಂಕ್ ಬಳಸಬೇಡಿ; ಅಧಿಕೃತ ಆಪ್ ತೆರೆಯಿರಿ.","steps":["SMS ನಲ್ಲಿನ ಲಿಂಕ್ ಒತ್ತಬೇಡಿ ಅಥವಾ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಬೇಡಿ.","ಸಂಸ್ಥೆಯ ಅಧಿಕೃತ ಆಪ್ ತೆರೆಯಿರಿ ಅಥವಾ ಅದರ ವಿಳಾಸ ನೀವೇ ಟೈಪ್ ಮಾಡಿ.","SMS ಅನ್ನು 1909 ಗೆ ಫಾರ್ವರ್ಡ್ ಮಾಡಿ; ಮೋಸವಾದರೆ cybercrime.gov.in ನಲ್ಲಿ ವರದಿ ಮಾಡಿ.","ವಿವರ ಹಂಚಿಕೊಂಡಿದ್ದರೆ ಬ್ಯಾಂಕ್ ಮತ್ತು 1930 ಗೆ ಕರೆ ಮಾಡಿ."],"simple":"ಅನಿರೀಕ್ಷಿತ SMS ಲಿಂಕ್ ಒತ್ತಬೇಡಿ. ಅಧಿಕೃತ ಆಪ್ ತೆರೆಯಿರಿ, ಸಂದೇಶ ವರದಿ ಮಾಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"SMS आसानी से नकली बनाया जा सकता है: नकली संदेश भी बैंक के नाम से दिख सकता है। अनजाने SMS के लिंक का इस्तेमाल न करें; आधिकारिक ऐप खोलें।","steps":["SMS के लिंक पर न दबाएं और नंबर पर कॉल न करें।","संस्था का आधिकारिक ऐप खोलें या उसका पता खुद टाइप करें।","SMS को 1909 पर forward करें; धोखा हो तो cybercrime.gov.in पर शिकायत करें।","विवरण साझा कर दिया हो तो बैंक और 1930 पर कॉल करें।"],"simple":"अनजाने SMS के लिंक पर न दबाएं। आधिकारिक ऐप खोलें और संदेश की शिकायत करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"email_phishing","title":"An email asks me to sign in, pay or open an attachment","keywords":["email","e-mail","gmail","email scam","mail attachment","invoice attachment","email link","phishing email","mail from bank"],"summary":"Email phishing copies logos, signatures and reply addresses. Check the real sender domain, and never sign in through a link in an unexpected email.","steps":["Do not open attachments or click links in unexpected email.","Check the sender's full address, not just the display name.","Open the service in a new tab by typing its address, then check the message there.","Report the email to your provider and at cybercrime.gov.in if money or data was lost."],"sources":[{"name":"CERT-In","url":"https://www.cert-in.org.in/"},{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["phishing","banking","password","suspicious_message"],"example":"An email that looks like a bank statement says a password expires today. The reply-to address is a free mail account, and the link leads to a credential page.","prevention":["Hover over links to see the real destination before clicking.","Do not open unexpected invoices or archives, even from known contacts.","Use two-factor authentication on email and banking accounts.","Report phishing to your email provider so others are protected."],"simple":"Do not click. Check the sender's real address, then open the bank or service yourself in a new tab.","why":"Display names and logos are trivial to copy. The sender domain and the link destination are much harder to disguise, so they are the details worth checking.","actions":[{"label":"Scan an email","href":"/scan?group=messages&mode=email","kind":"internal"},{"label":"Check a link","href":"/scan?group=links&mode=url","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ಇಮೇಲ್ phishing ಲೋಗೋ, signature ಮತ್ತು reply ವಿಳಾಸ ನಕಲಿಸುತ್ತದೆ. ನಿಜವಾದ sender domain ಪರಿಶೀಲಿಸಿ; ಅನಿರೀಕ್ಷಿತ ಇಮೇಲ್‌ನ ಲಿಂಕ್‌ನಿಂದ ಎಂದಿಗೂ sign in ಮಾಡಬೇಡಿ.","steps":["ಅನಿರೀಕ್ಷಿತ ಇಮೇಲ್‌ನ attachment ಅಥವಾ ಲಿಂಕ್ ತೆರೆಯಬೇಡಿ.","Display name ಅಲ್ಲ, sender ನ ಪೂರ್ಣ ವಿಳಾಸ ಪರಿಶೀಲಿಸಿ.","ಹೊಸ ಟ್ಯಾಬ್‌ನಲ್ಲಿ ಸೇವೆಯ ವಿಳಾಸ ಟೈಪ್ ಮಾಡಿ, ಅಲ್ಲಿ ಸಂದೇಶ ಪರಿಶೀಲಿಸಿ.","ಹಣ ಅಥವಾ ಡೇಟಾ ಹೋದರೆ ಇಮೇಲ್ provider ಮತ್ತು cybercrime.gov.in ಗೆ ವರದಿ ಮಾಡಿ."],"simple":"ಲಿಂಕ್ ಒತ್ತಬೇಡಿ. Sender ನ ನಿಜವಾದ ವಿಳಾಸ ನೋಡಿ, ನಂತರ ಹೊಸ ಟ್ಯಾಬ್‌ನಲ್ಲಿ ಸೇವೆ ತೆರೆಯಿರಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"ईमेल phishing logo, signature और reply पता नकल करता है। असली sender domain जांचें; अनजाने ईमेल के लिंक से कभी sign in न करें।","steps":["अनजाने ईमेल का attachment या लिंक न खोलें।","Display name नहीं, sender का पूरा पता जांचें।","नए टैब में सेवा का पता टाइप करें और वहां संदेश जांचें।","पैसा या डेटा गया हो तो ईमेल provider और cybercrime.gov.in पर शिकायत करें।"],"simple":"लिंक न दबाएं। Sender का असली पता देखें, फिर नए टैब में सेवा खोलें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"password","title":"How do I keep passwords and logins safe?","keywords":["password","passphrase","strong password","password manager","two factor","two step verification","2fa","login security","change password","password safety"],"summary":"Use a long, unique password for every important account, store them in a password manager, and turn on two-factor authentication. Never reuse your bank password anywhere else.","steps":["Make passwords at least 12-16 characters; length matters more than symbols.","Use a different password for email, banking and social accounts.","Turn on two-factor authentication, preferably an authenticator app rather than SMS.","If a password may be exposed, change it immediately and review active sessions."],"sources":[{"name":"CISA - strong passwords","url":"https://www.cisa.gov/secure-our-world/use-strong-passwords"},{"name":"CERT-In","url":"https://www.cert-in.org.in/"}],"related":["otp","account_hacked","privacy"],"example":"The same password is used for email, shopping and banking. One shopping-site breach lets an attacker try the same login on your bank and email.","prevention":["Use a reputable password manager to generate and store unique passwords.","Enable two-factor authentication on email first; it is the recovery key for other accounts.","Do not share passwords in chat, email or calls, even with 'support'.","Check haveibeenpwned.com for known breaches and change exposed passwords."],"simple":"Use a long, different password for each account and turn on two-factor authentication.","why":"Attackers reuse leaked passwords across sites. A unique password limits one breach to one account, and two-factor authentication blocks a login even when the password is stolen.","actions":[{"label":"Learn password safety","href":"/resources#academy","kind":"internal"},{"label":"Check a link","href":"/scan?group=links&mode=url","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ಪ್ರತಿ ಮುಖ್ಯ ಖಾತೆಗೆ ಉದ್ದವಾದ, ವಿಭಿನ್ನ ಪಾಸ್‌ವರ್ಡ್ ಬಳಸಿ, password manager ನಲ್ಲಿ ಇರಿಸಿ, two-factor authentication ಆನ್ ಮಾಡಿ. ಬ್ಯಾಂಕ್ ಪಾಸ್‌ವರ್ಡ್ ಬೇರೆಲ್ಲಿ ಬಳಸಬೇಡಿ.","steps":["ಕನಿಷ್ಠ 12-16 ಅಕ್ಷರದ ಪಾಸ್‌ವರ್ಡ್ ಮಾಡಿ; ಉದ್ದವು ಚಿಹ್ನೆಗಳಿಗಿಂತ ಮುಖ್ಯ.","ಇಮೇಲ್, ಬ್ಯಾಂಕ್ ಮತ್ತು ಸಾಮಾಜಿಕ ಖಾತೆಗಳಿಗೆ ಬೇರೆ ಬೇರೆ ಪಾಸ್‌ವರ್ಡ್ ಬಳಸಿ.","Two-factor authentication ಆನ್ ಮಾಡಿ; ಸಾಧ್ಯವಾದರೆ authenticator ಆಪ್ ಬಳಸಿ.","ಪಾಸ್‌ವರ್ಡ್ ಬಹಿರಂಗವಾದ ಸಾಧ್ಯತೆ ಇದ್ದರೆ ತಕ್ಷಣ ಬದಲಿಸಿ, active sessions ಪರಿಶೀಲಿಸಿ."],"simple":"ಪ್ರತಿ ಖಾತೆಗೆ ಉದ್ದವಾದ, ಬೇರೆ ಪಾಸ್‌ವರ್ಡ್ ಬಳಸಿ ಮತ್ತು two-factor authentication ಆನ್ ಮಾಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"हर महत्वपूर्ण खाते के लिए लंबा और अलग पासवर्ड रखें, password manager में संभालें और two-factor authentication चालू करें। बैंक का पासवर्ड कहीं और इस्तेमाल न करें।","steps":["कम से कम 12-16 अक्षर का पासवर्ड रखें; लंबाई चिह्नों से ज्यादा मायने रखती है।","ईमेल, बैंक और सोशल खातों के लिए अलग-अलग पासवर्ड रखें।","Two-factor authentication चालू करें; हो सके तो authenticator ऐप इस्तेमाल करें।","पासवर्ड लीक होने की आशंका हो तो तुरंत बदलें और active sessions जांचें।"],"simple":"हर खाते के लिए लंबा और अलग पासवर्ड रखें और two-factor authentication चालू करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"social_engineering","title":"Someone is pressuring or pretending to be someone I trust","keywords":["social engineering","pretending to be","impersonation","pressure","urgency","acting as support","fake officer","fake friend","someone is manipulating me","trust me"],"summary":"Social engineering attacks your trust, not your software. Urgency, authority, secrecy and a request for money or codes are the recurring pattern.","steps":["Slow down and verify the person through a channel you already know.","Do not let anyone rush you into a transfer, code or install.","Ask a family member or friend before acting on a large request.","Report impersonation to the real organisation and at cybercrime.gov.in."],"sources":[{"name":"CERT-In","url":"https://www.cert-in.org.in/"},{"name":"National Cyber Crime Reporting Portal","url":"https://cybercrime.gov.in/"},{"name":"National cyber-fraud helpline","url":"tel:1930","note":"Call 1930 immediately if money has left your account."}],"related":["digital_arrest","otp","account_hacked","suspicious_message"],"example":"A caller claims to be from your bank's fraud team and warns that your account is at risk. They ask you to move money to a 'safe account' while the call continues.","prevention":["Hang up and call the organisation on its official number.","Remember that no real support agent needs your OTP or remote access.","Do not keep the call secret or act while frightened.","Verify unusual requests with someone you trust before paying."],"simple":"Stop and check the person through an official number. Urgency and secrecy are warning signs.","why":"Fraudsters imitate authority and create a deadline so you act before thinking. Independent verification breaks the story they are trying to keep you inside.","actions":[{"label":"Open emergency help","href":"/protection#emergency","kind":"internal"},{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"Social engineering ನಿಮ್ಮ ನಂಬಿಕೆಯನ್ನು ದಾಳಿ ಮಾಡುತ್ತದೆ, software ಅಲ್ಲ. ತುರ್ತು, ಅಧಿಕಾರ, ರಹಸ್ಯ ಮತ್ತು ಹಣ ಅಥವಾ ಕೋಡ್ ಕೋರಿಕೆ ಪುನರಾವರ್ತಿತ ಮಾದರಿ.","steps":["ನಿಧಾನವಾಗಿ, ನೀವು ಈಗಾಗಲೇ ತಿಳಿದ ಮಾರ್ಗದಲ್ಲಿ ವ್ಯಕ್ತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.","ಯಾರೂ ನಿಮ್ಮನ್ನು ಹಣ ವರ್ಗಾವಣೆ, ಕೋಡ್ ಅಥವಾ install ಗೆ ತ್ವರಿತಗೊಳಿಸಬಾರದು.","ದೊಡ್ಡ ಕೋರಿಕೆಗೆ ಮೊದಲು ಕುಟುಂಬದವರಿಗೆ ಅಥವಾ ಸ್ನೇಹಿತರಿಗೆ ಕೇಳಿ.","ನಕಲಿ ವ್ಯಕ್ತಿತ್ವವನ್ನು ನಿಜವಾದ ಸಂಸ್ಥೆ ಮತ್ತು cybercrime.gov.in ಗೆ ವರದಿ ಮಾಡಿ."],"simple":"ನಿಲ್ಲಿಸಿ, ಅಧಿಕೃತ ಸಂಖ್ಯೆಯಲ್ಲಿ ವ್ಯಕ್ತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ. ತುರ್ತು ಮತ್ತು ರಹಸ್ಯ ಎಚ್ಚರಿಕೆ ಸಂಕೇತ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"Social engineering आपके भरोसे पर हमला करता है, software पर नहीं। जल्दबाजी, अधिकार, गोपनीयता और पैसे या कोड की मांग इसका बार-बार दिखने वाला पैटर्न है।","steps":["रुकें और जिस माध्यम से आप पहले से जानते हैं उससे व्यक्ति की पुष्टि करें।","कोई आपको पैसा भेजने, कोड बताने या install करने के लिए जल्दी न करे।","बड़ी मांग से पहले परिवार या दोस्त से सलाह लें।","नकली पहचान की शिकायत असली संस्था और cybercrime.gov.in पर करें।"],"simple":"रुकें और आधिकारिक नंबर पर व्यक्ति की पुष्टि करें। जल्दबाजी और गोपनीयता चेतावनी संकेत हैं।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"privacy","title":"What happens to my messages and personal data?","keywords":["privacy","my data","do you store","do you save","personal information","tracking","what happens to my message","is this private","data protection","delete my data"],"summary":"The website scans are processed for the request and the assistant keeps only short-lived routing context in memory, never your raw message. The Chrome extension works locally by default.","steps":["Do not paste real OTPs, passwords, card numbers or private documents into any assistant.","Use the Chrome extension for local checks; hosted answers need explicit consent each time.","Session memory holds topic, language and channel only, and is cleared on reset or expiry.","Read the privacy page for the exact data flow and retention limits."],"sources":[{"name":"Extension privacy","url":"https://cg-shield.vercel.app/extension-privacy"},{"name":"Privacy and security documentation","url":"https://github.com/charan-am/CyberScamDetection"}],"related":["project","extension_help","password"],"example":"You paste a suspicious SMS with your name in it. The scan returns a result, and the assistant remembers only that the topic was an SMS scam, not the message text.","prevention":["Remove names, account numbers and codes before sharing a message for analysis.","Use the local extension when you do not want to send text anywhere.","Clear the chat when you are finished.","Check the privacy page before enabling any hosted feature."],"simple":"The assistant keeps only topic and language in memory, not your raw message. Never paste real codes.","why":"Short-lived, non-content context makes follow-ups work without building a profile of the user. Raw messages are not needed after a reply is produced.","actions":[{"label":"Privacy and permissions","href":"/extension-privacy","kind":"internal"}],"quickReplies":["Give an example","How do I prevent this?","What should I do?"],"locales":{"kn":{"summary":"ವೆಬ್‌ಸೈಟ್ scan ವಿನಂತಿಗಾಗಿ ಮಾತ್ರ process ಆಗುತ್ತದೆ; assistant ಕೇವಲ ಅಲ್ಪಕಾಲಿಕ routing context ಅನ್ನು memory ನಲ್ಲಿ ಇಟ್ಟುಕೊಳ್ಳುತ್ತದೆ, ನಿಮ್ಮ raw ಸಂದೇಶವಲ್ಲ. Chrome extension default ಆಗಿ locally ಕೆಲಸ ಮಾಡುತ್ತದೆ.","steps":["ಯಾವುದೇ assistant ಗೆ ನಿಜವಾದ OTP, ಪಾಸ್‌ವರ್ಡ್, ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಅಥವಾ ಖಾಸಗಿ ದಾಖಲೆ paste ಮಾಡಬೇಡಿ.","Local ಪರಿಶೀಲನೆಗೆ Chrome extension ಬಳಸಿ; hosted ಉತ್ತರಕ್ಕೆ ಪ್ರತಿ ಬಾರಿ ಸ್ಪಷ್ಟ ಅನುಮತಿ ಬೇಕು.","Session memory topic, language ಮತ್ತು channel ಮಾತ್ರ ಇಟ್ಟುಕೊಳ್ಳುತ್ತದೆ; reset ಅಥವಾ expiry ನಲ್ಲಿ ಅಳಿಸುತ್ತದೆ.","ನಿಖರ data flow ಮತ್ತು retention ಗಾಗಿ privacy ಪುಟ ಓದಿ."],"simple":"Assistant topic ಮತ್ತು language ಮಾತ್ರ ನೆನಪಿಟ್ಟುಕೊಳ್ಳುತ್ತದೆ, raw ಸಂದೇಶವಲ್ಲ. ನಿಜವಾದ ಕೋಡ್ paste ಮಾಡಬೇಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"वेबसाइट scan केवल अनुरोध के लिए process होता है; assistant memory में सिर्फ थोड़ी देर का routing context रखता है, आपका raw संदेश नहीं। Chrome extension डिफ़ॉल्ट रूप से locally काम करता है।","steps":["किसी भी assistant में असली OTP, पासवर्ड, कार्ड नंबर या निजी दस्तावेज paste न करें।","Local जांच के लिए Chrome extension इस्तेमाल करें; hosted उत्तर के लिए हर बार स्पष्ट सहमति चाहिए।","Session memory सिर्फ topic, language और channel रखती है; reset या expiry पर मिट जाती है।","सटीक data flow और retention के लिए privacy पेज पढ़ें।"],"simple":"Assistant सिर्फ topic और language याद रखता है, raw संदेश नहीं। असली कोड paste न करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"website_help","title":"How do I use the CG Smart Shield website?","keywords":["website","how to use","use the website","scanner","scan page","scan a message","scan sms","scan a link","scan","where do i scan","cg smart shield website","check a message","check a link"],"summary":"Open Scan, choose the message, link or image tab, then paste the text or upload a screenshot. The result separates the trained SMS model's evidence from rule-based warning signs.","steps":["Go to /scan and choose Messages, Links or Images.","Paste the message text or upload a screenshot; do not include real OTPs or passwords.","Read the warning signs and the guidance separately from the model score.","Use the emergency page if money has already moved."],"sources":[{"name":"CG Smart Shield","url":"https://cg-shield.vercel.app/"},{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"}],"related":["extension_help","project","phishing"],"example":"To check an SMS, open Scan, select Messages and SMS, paste the text, and press Scan. The result shows the model's label and the rule indicators it found.","prevention":["Remove personal details before pasting a message.","Use the right tab: SMS text, a URL, or an image screenshot.","Treat every result as guidance, not a guarantee.","Open links from the result only if you trust the destination."],"simple":"Open Scan, pick Messages, Links or Images, add the content and read the result.","why":"The website runs the same validation and explanation code as the API, so the page, the API and the extension describe warning signs consistently.","actions":[{"label":"Open the scanner","href":"/scan","kind":"internal"},{"label":"Scan an SMS","href":"/scan?group=messages&mode=sms","kind":"internal"},{"label":"Check a link","href":"/scan?group=links&mode=url","kind":"internal"}],"quickReplies":["How do I scan an SMS?","How do I check a link?","What do the results mean?"],"locales":{"kn":{"summary":"Scan ತೆರೆಯಿರಿ, Messages, Links ಅಥವಾ Images ಟ್ಯಾಬ್ ಆಯ್ಕೆ ಮಾಡಿ, ನಂತರ ಪಠ್ಯ paste ಮಾಡಿ ಅಥವಾ screenshot upload ಮಾಡಿ. ಫಲಿತಾಂಶವು SMS ಮಾದರಿಯ ಸಾಕ್ಷ್ಯ ಮತ್ತು rule ಆಧಾರಿತ ಎಚ್ಚರಿಕೆಗಳನ್ನು ಬೇರೆ ಬೇರೆ ತೋರಿಸುತ್ತದೆ.","steps":["/scan ಗೆ ಹೋಗಿ Messages, Links ಅಥವಾ Images ಆಯ್ಕೆ ಮಾಡಿ.","ಸಂದೇಶ paste ಮಾಡಿ ಅಥವಾ screenshot upload ಮಾಡಿ; ನಿಜವಾದ OTP ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಸೇರಿಸಬೇಡಿ.","ಎಚ್ಚರಿಕೆ ಸಂಕೇತ ಮತ್ತು ಸಲಹೆಯನ್ನು model score ನಿಂದ ಬೇರೆಯಾಗಿ ಓದಿ.","ಹಣ ಹೋಗಿದ್ದರೆ emergency ಪುಟ ಬಳಸಿ."],"simple":"Scan ತೆರೆಯಿರಿ, Messages, Links ಅಥವಾ Images ಆಯ್ಕೆ ಮಾಡಿ, ವಿಷಯ ಸೇರಿಸಿ, ಫಲಿತಾಂಶ ಓದಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"Scan खोलें, Messages, Links या Images टैब चुनें, फिर टेक्स्ट paste करें या screenshot upload करें। परिणाम SMS मॉडल के सबूत और rule आधारित चेतावनियों को अलग-अलग दिखाता है।","steps":["/scan जाएं और Messages, Links या Images चुनें।","संदेश paste करें या screenshot upload करें; असली OTP या पासवर्ड न डालें।","चेतावनी संकेत और सलाह को model score से अलग पढ़ें।","पैसा गया हो तो emergency पेज इस्तेमाल करें।"],"simple":"Scan खोलें, Messages, Links या Images चुनें, सामग्री डालें और परिणाम पढ़ें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"extension_help","title":"How do I install and use the Chrome extension?","keywords":["extension","chrome extension","browser extension","addon","install extension","install the extension","toolbar","side panel","cg smart protection","chrome","edge","brave"],"summary":"CG Smart Protection is a developer-preview extension for desktop Chrome 116+ (and Chromium browsers). Download the ZIP, verify its SHA-256, extract it, then load the folder from chrome://extensions with Developer mode on.","steps":["Open Get Protected and download the Chrome ZIP from the Chrome section.","Verify the SHA-256 shown on the page, then extract the ZIP.","Open chrome://extensions, enable Developer mode, choose Load unpacked and select the extracted folder.","Pin CG from the toolbar. Link warnings require your permission; clean results are not guarantees."],"sources":[{"name":"CG Smart Shield","url":"https://cg-shield.vercel.app/"},{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"}],"related":["download_help","website_help","privacy"],"example":"After loading the folder, select text on a page and use the CG menu, or open the side panel from the toolbar. The local analyzer explains warning signs without uploading the page.","prevention":["Download only from the official CG Smart Shield download page.","Check the checksum before loading the extension.","Keep the extracted folder in place; Chrome loads it from there.","Do not disable browser security warnings to install any extension."],"simple":"Download the ZIP from Get Protected, extract it, then load the folder in chrome://extensions with Developer mode.","why":"The preview is distributed as an unpacked developer build, so Chrome needs the folder rather than a store install. Verifying the checksum confirms the file matches the published build.","actions":[{"label":"Chrome download and setup","href":"/download#download-chrome","kind":"internal"},{"label":"Privacy and permissions","href":"/extension-privacy","kind":"internal"}],"quickReplies":["Where is the Chrome download?","What permissions does it need?","How do I check a link?"],"locales":{"kn":{"summary":"CG Smart Protection desktop Chrome 116+ (ಮತ್ತು Chromium ಬ್ರೌಸರ್) ಗಾಗಿ developer-preview extension. ZIP ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ, SHA-256 ಪರಿಶೀಲಿಸಿ, extract ಮಾಡಿ, chrome://extensions ನಲ್ಲಿ Developer mode ಆನ್ ಮಾಡಿ Load unpacked ಮೂಲಕ ಫೋಲ್ಡರ್ ಆಯ್ಕೆ ಮಾಡಿ.","steps":["Get Protected ತೆರೆಯಿರಿ, Chrome ವಿಭಾಗದಿಂದ ZIP ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ.","ಪುಟದಲ್ಲಿ ತೋರಿಸಿದ SHA-256 ಪರಿಶೀಲಿಸಿ, ZIP extract ಮಾಡಿ.","chrome://extensions ತೆರೆಯಿರಿ, Developer mode ಆನ್ ಮಾಡಿ, Load unpacked ಆಯ್ಕೆ ಮಾಡಿ ಫೋಲ್ಡರ್ ಆಯ್ಕೆ ಮಾಡಿ.","Toolbar ನಿಂದ CG pin ಮಾಡಿ. Link ಎಚ್ಚರಿಕೆಗೆ ನಿಮ್ಮ ಅನುಮತಿ ಬೇಕು; clean ಫಲಿತಾಂಶ ಖಾತರಿ ಅಲ್ಲ."],"simple":"Get Protected ನಿಂದ ZIP ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ, extract ಮಾಡಿ, chrome://extensions ನಲ್ಲಿ Developer mode ಆನ್ ಮಾಡಿ Load unpacked ಮಾಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"CG Smart Protection डेस्कटॉप Chrome 116+ (और Chromium ब्राउज़र) के लिए developer-preview extension है। ZIP डाउनलोड करें, SHA-256 जांचें, extract करें, chrome://extensions में Developer mode चालू कर Load unpacked से फ़ोल्डर चुनें।","steps":["Get Protected खोलें और Chrome सेक्शन से ZIP डाउनलोड करें।","पेज पर दिखा SHA-256 जांचें और ZIP extract करें।","chrome://extensions खोलें, Developer mode चालू करें, Load unpacked चुनें और फ़ोल्डर चुनें।","Toolbar से CG pin करें। Link चेतावनी के लिए आपकी अनुमति चाहिए; clean परिणाम गारंटी नहीं है।"],"simple":"Get Protected से ZIP डाउनलोड करें, extract करें, chrome://extensions में Developer mode चालू कर Load unpacked करें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"android_help","title":"How do I install the Android app?","keywords":["android","android app","apk","mobile app","phone app","install on android","android download"],"summary":"The Android build is a developer-preview APK on the Get Protected page. Download it on the phone, allow installation for that file, and keep Play Protect enabled.","steps":["Open Get Protected, expand Other browsers and Android, and choose Android.","Download the APK on the phone and open it from Downloads.","Allow installs from that source only when the system asks, then finish the install.","Do not disable Play Protect; revoke the installer permission afterwards if you granted it."],"sources":[{"name":"CG Smart Shield","url":"https://cg-shield.vercel.app/"},{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"}],"related":["download_help","extension_help","privacy"],"example":"On an Android phone, the download page detects Android and recommends the APK. The guide walks through the install and the permission prompt.","prevention":["Install only the APK linked from the official download page.","Compare the published checksum when you can.","Keep Play Protect on and do not install from unknown sites.","Remove the installer permission after installation."],"simple":"Download the APK from Get Protected on your phone, open it, and allow the install when asked.","why":"The app is not distributed through a store in this preview, so Android asks you to confirm installing from the browser or file manager. That permission can be revoked afterwards.","actions":[{"label":"Android download and setup","href":"/download#download-android","kind":"internal"}],"quickReplies":["Where is the Android download?","Is the APK safe to install?","What does the app do?"],"locales":{"kn":{"summary":"Android build Get Protected ಪುಟದಲ್ಲಿ developer-preview APK ಆಗಿದೆ. ಫೋನಿನಲ್ಲಿ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ, ಆ ಫೈಲ್‌ಗೆ install ಅನುಮತಿ ಕೊಡಿ, Play Protect ಆನ್ ಇರಿಸಿ.","steps":["Get Protected ತೆರೆಯಿರಿ, Other browsers and Android ವಿಸ್ತರಿಸಿ, Android ಆಯ್ಕೆ ಮಾಡಿ.","APK ಫೋನಿನಲ್ಲಿ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ Downloads ನಿಂದ ತೆರೆಯಿರಿ.","System ಕೇಳಿದಾಗ ಆ ಮೂಲದಿಂದ install ಅನುಮತಿ ಕೊಡಿ, install ಪೂರ್ಣ ಮಾಡಿ.","Play Protect ಆಫ್ ಮಾಡಬೇಡಿ; ಅನುಮತಿ ಕೊಟ್ಟರೆ ನಂತರ installer ಅನುಮತಿ withdraw ಮಾಡಿ."],"simple":"Get Protected ನಿಂದ ಫೋನಿನಲ್ಲಿ APK ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ, ತೆರೆಯಿರಿ, ಕೇಳಿದಾಗ install ಅನುಮತಿ ಕೊಡಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"Android build Get Protected पेज पर developer-preview APK है। फोन पर डाउनलोड करें, उस फ़ाइल को install की अनुमति दें और Play Protect चालू रखें।","steps":["Get Protected खोलें, Other browsers and Android खोलें, Android चुनें।","APK फोन पर डाउनलोड करें और Downloads से खोलें।","सिस्टम पूछे तो उस स्रोत से install की अनुमति दें और install पूरा करें।","Play Protect बंद न करें; अनुमति दी हो तो बाद में installer अनुमति withdraw करें।"],"simple":"Get Protected से फोन पर APK डाउनलोड करें, खोलें और पूछे जाने पर install की अनुमति दें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"download_help","title":"Which download should I choose?","keywords":["download","downloads","install","setup","which file","zip","checksum","version","get protected","download option"],"summary":"Get Protected lists the Chrome developer build first, then other browsers and Android. Choose the package for your device, verify the SHA-256, and follow the matching setup guide.","steps":["Use the recommended card for your browser or phone, or expand Other browsers and Android.","Download the ZIP or APK and compare its SHA-256 with the published value.","Follow the step-by-step guide for that platform.","Keep the original download until the install is confirmed."],"sources":[{"name":"CG Smart Shield","url":"https://cg-shield.vercel.app/"},{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"}],"related":["extension_help","android_help","privacy"],"example":"On Chrome desktop, use the Chrome card. On Android, expand Other browsers and Android and choose the Android card. Firefox needs its own package.","prevention":["Download only from cg-shield.vercel.app, not from forwarded links.","Verify the checksum before installing.","Do not disable browser or device security to force an install.","Read the permissions page before enabling link checks."],"simple":"Open Get Protected, pick your browser or Android, check the checksum, and follow the steps.","why":"Browsers package extensions differently and Android uses an APK, so each platform has its own file and install steps. The checksum confirms the file was not altered.","actions":[{"label":"Open downloads","href":"/download","kind":"internal"}],"quickReplies":["Chrome setup","Android setup","How do I verify the checksum?"],"locales":{"kn":{"summary":"Get Protected ಪುಟದಲ್ಲಿ ಮೊದಲು Chrome developer build, ನಂತರ ಇತರ ಬ್ರೌಸರ್ ಮತ್ತು Android ಇವೆ. ನಿಮ್ಮ ಸಾಧನಕ್ಕೆ ಸರಿಯಾದ package ಆಯ್ಕೆ ಮಾಡಿ, SHA-256 ಪರಿಶೀಲಿಸಿ, setup ಸೂಚನೆ ಅನುಸರಿಸಿ.","steps":["ನಿಮ್ಮ ಬ್ರೌಸರ್ ಅಥವಾ ಫೋನಿಗೆ ಶಿಫಾರಸು ಮಾಡಿದ card ಬಳಸಿ, ಅಥವಾ Other browsers and Android ವಿಸ್ತರಿಸಿ.","ZIP ಅಥವಾ APK ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ, SHA-256 ಅನ್ನು ಪ್ರಕಟಿತ ಮೌಲ್ಯದೊಂದಿಗೆ ಹೋಲಿಸಿ.","ಆ platform ನ step-by-step guide ಅನುಸರಿಸಿ.","Install ಖಚಿತವಾಗುವವರೆಗೆ ಮೂಲ ಡೌನ್‌ಲೋಡ್ ಇಟ್ಟುಕೊಳ್ಳಿ."],"simple":"Get Protected ತೆರೆಯಿರಿ, ನಿಮ್ಮ browser ಅಥವಾ Android ಆಯ್ಕೆ ಮಾಡಿ, checksum ನೋಡಿ, steps ಅನುಸರಿಸಿ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"Get Protected पेज पर पहले Chrome developer build, फिर दूसरे ब्राउज़र और Android हैं। अपने डिवाइस का सही package चुनें, SHA-256 जांचें और setup निर्देश मानें।","steps":["अपने ब्राउज़र या फोन के लिए सुझाया card इस्तेमाल करें, या Other browsers and Android खोलें।","ZIP या APK डाउनलोड करें और SHA-256 को प्रकाशित मान से मिलाएं।","उस platform के step-by-step guide का पालन करें।","Install पक्का होने तक मूल डाउनलोड रखें।"],"simple":"Get Protected खोलें, अपना browser या Android चुनें, checksum देखें और steps मानें।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"project","title":"What is CG Smart Shield and how is it built?","keywords":["project","cg smart shield","what is cg smart shield","what is this","architecture","tech stack","how does this work","about this site","who built this","system design"],"summary":"CG Smart Shield is a local-first cyber-safety project: a Next.js website, a FastAPI service, a trained English SMS classifier, a Chrome extension and an Android app. Scanners combine model evidence with transparent rules.","steps":["The website provides scan, download, protection and resource pages.","The API validates input, runs the SMS model or rule checks and returns explanations.","The Chrome extension analyzes locally by default; hosted answers need explicit consent.","The Android app provides the mobile guidance experience."],"sources":[{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"},{"name":"CG Smart Shield","url":"https://cg-shield.vercel.app/"}],"related":["ml_methodology","website_help","extension_help","privacy"],"example":"A message pasted into the website is validated by the API, scored by the SMS model when the channel is SMS, and combined with rule indicators such as OTP or payment requests.","prevention":["Use the official site and downloads only.","Treat results as guidance, not a guarantee.","Read the model card before relying on scores.","Keep the extension and app updated from the official page."],"simple":"It is a website, API, SMS model, Chrome extension and Android app that explain scam warning signs.","why":"The project keeps the model small and inspectable, runs the same service behind the website and API, and avoids sending data to third parties by default.","actions":[{"label":"Explore the project","href":"/","kind":"internal"},{"label":"Read the docs","href":"https://github.com/charan-am/CyberScamDetection","kind":"external"}],"quickReplies":["How does the model work?","How accurate is it?","What can the assistant do?"],"locales":{"kn":{"summary":"CG Smart Shield ಒಂದು local-first cyber-safety ಯೋಜನೆ: Next.js ವೆಬ್‌ಸೈಟ್, FastAPI ಸೇವೆ, ತರಬೇತಿ ಪಡೆದ ಇಂಗ್ಲಿಷ್ SMS classifier, Chrome extension ಮತ್ತು Android ಆಪ್. Scanner ಗಳು model ಸಾಕ್ಷ್ಯ ಮತ್ತು ಪಾರದರ್ಶಕ rules ಸೇರಿಸುತ್ತವೆ.","steps":["ವೆಬ್‌ಸೈಟ್ scan, download, protection ಮತ್ತು resources ಪುಟ ಒದಗಿಸುತ್ತದೆ.","API input ಪರಿಶೀಲಿಸಿ SMS model ಅಥವಾ rules ಚಲಾಯಿಸಿ ವಿವರಣೆ ನೀಡುತ್ತದೆ.","Chrome extension default ಆಗಿ locally ವಿಶ್ಲೇಷಿಸುತ್ತದೆ; hosted ಉತ್ತರಕ್ಕೆ ಸ್ಪಷ್ಟ ಅನುಮತಿ ಬೇಕು.","Android ಆಪ್ ಮೊಬೈಲ್ ಮಾರ್ಗದರ್ಶನ ಒದಗಿಸುತ್ತದೆ."],"simple":"ಇದು ವೆಬ್‌ಸೈಟ್, API, SMS model, Chrome extension ಮತ್ತು Android ಆಪ್ ಸೇರಿ ಮೋಸದ ಎಚ್ಚರಿಕೆ ವಿವರಿಸುವ ಯೋಜನೆ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"CG Smart Shield एक local-first cyber-safety प्रोजेक्ट है: Next.js वेबसाइट, FastAPI सेवा, प्रशिक्षित अंग्रेज़ी SMS classifier, Chrome extension और Android ऐप। Scanner model सबूत और पारदर्शी rules को साथ दिखाते हैं।","steps":["वेबसाइट scan, download, protection और resources पेज देती है।","API input जांचता है, SMS model या rules चलाता है और व्याख्या लौटाता है।","Chrome extension डिफ़ॉल्ट रूप से locally विश्लेषण करता है; hosted उत्तर के लिए स्पष्ट सहमति चाहिए।","Android ऐप मोबाइल मार्गदर्शन देता है।"],"simple":"यह वेबसाइट, API, SMS model, Chrome extension और Android ऐप से धोखे के संकेत समझाने वाला प्रोजेक्ट है।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"ml_methodology","title":"How was the SMS model trained?","keywords":["machine learning","ml model","dataset","which dataset","what dataset","training data","tf-idf","tfidf","train test split","training split","split","data split","threshold","decision threshold","f2","seed","how was the model trained","methodology","sms spam collection","uci dataset"],"summary":"The model is trained on the UCI SMS Spam Collection: 5,574 raw English SMS messages, 430 exact duplicates removed, leaving 5,144 unique messages split 4,115 train, 514 validation and 515 test with seed 42.","steps":["Text is converted with TF-IDF word 1-2 grams, min_df 2, max_features 20,000 and sublinear_tf.","Logistic Regression uses liblinear, class_weight balanced, C=10 and max_iter 1000.","The decision threshold 0.27 was chosen on the validation set to maximise F2, then the model was refit on train plus validation.","The held-out test set was used once for the reported metrics."],"sources":[{"name":"UCI SMS Spam Collection","url":"https://archive.ics.uci.edu/dataset/228/sms+spam+collection"},{"name":"scikit-learn LogisticRegression","url":"https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html"},{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"}],"related":["model_performance","logistic_regression","model_limits","project"],"example":"A message such as 'Congratulations! You won a cash prize, call now' becomes TF-IDF features, and the model returns a spam probability that is compared with the 0.27 threshold.","prevention":["Do not treat the score as proof; read the rule indicators and guidance.","Remember the model is validated only for English SMS.","Check the model card for the exact split and metrics.","Report obvious errors so the limitations stay visible."],"simple":"It learned from 5,144 unique English SMS messages using TF-IDF and Logistic Regression, then was tested once on 515 held-out messages.","why":"Deduplication prevents near-identical messages from leaking across splits, and a validation-only threshold keeps the test set independent for an honest final estimate.","actions":[{"label":"Read the model card","href":"https://github.com/charan-am/CyberScamDetection","kind":"external"}],"quickReplies":["What are the metrics?","Why Logistic Regression?","Does it work for WhatsApp?"],"locales":{"kn":{"summary":"ಮಾದರಿಯನ್ನು UCI SMS Spam Collection ನಲ್ಲಿ ತರಬೇತಿ ಮಾಡಲಾಗಿದೆ: 5,574 raw ಇಂಗ್ಲಿಷ್ SMS, 430 ನಕಲಿ ಸಂದೇಶ ತೆಗೆದು 5,144 unique, seed 42 ನೊಂದಿಗೆ 4,115 train, 514 validation, 515 test ವಿಭಾಗ.","steps":["TF-IDF word 1-2 grams, min_df 2, max_features 20,000, sublinear_tf ಬಳಸಲಾಗಿದೆ.","Logistic Regression liblinear, class_weight balanced, C=10, max_iter 1000.","Validation ನಲ್ಲಿ F2 ಗರಿಷ್ಠ ಮಾಡಲು threshold 0.27 ಆಯ್ಕೆ ಮಾಡಿ, train+validation ನಲ್ಲಿ ಮರು ತರಬೇತಿ ಮಾಡಲಾಗಿದೆ.","Test ಸೆಟ್ ಒಮ್ಮೆ ಮಾತ್ರ ಅಂತಿಮ metrics ಗಾಗಿ ಬಳಸಲಾಗಿದೆ."],"simple":"5,144 unique ಇಂಗ್ಲಿಷ್ SMS ನಿಂದ TF-IDF ಮತ್ತು Logistic Regression ಕಲಿತು, 515 held-out ಸಂದೇಶಗಳಲ್ಲಿ ಒಮ್ಮೆ ಪರೀಕ್ಷಿಸಲಾಗಿದೆ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"मॉडल UCI SMS Spam Collection पर प्रशिक्षित है: 5,574 raw अंग्रेज़ी SMS, 430 exact duplicate हटाने के बाद 5,144 unique, seed 42 के साथ 4,115 train, 514 validation, 515 test।","steps":["TF-IDF word 1-2 grams, min_df 2, max_features 20,000, sublinear_tf इस्तेमाल हुआ।","Logistic Regression liblinear, class_weight balanced, C=10, max_iter 1000।","Validation पर F2 बढ़ाने के लिए threshold 0.27 चुना गया, फिर train+validation पर दोबारा प्रशिक्षण हुआ।","Test सेट का उपयोग सिर्फ एक बार अंतिम metrics के लिए हुआ।"],"simple":"5,144 unique अंग्रेज़ी SMS से TF-IDF और Logistic Regression सीखा, फिर 515 held-out संदेशों पर एक बार परखा गया।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"model_performance","title":"How accurate is the SMS model?","keywords":["accuracy","precision","recall","f1","f1 score","metrics","how accurate","what is the accuracy","model performance","confusion matrix","roc auc","test results"],"summary":"On the 515 held-out English SMS test messages, the model reached 98.45% accuracy, 89.86% precision, 98.41% recall and 93.94% F1. These numbers apply only to that dataset and channel.","steps":["Accuracy 98.45%, precision 89.86%, recall 98.41%, F1 93.94%.","ROC-AUC 99.81% and PR-AUC 98.89%.","Confusion matrix: 445 true negatives, 7 false positives, 1 false negative, 62 true positives.","A keyword baseline reached 68.42% F1, so the model is a clear improvement but not perfect."],"sources":[{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"},{"name":"UCI SMS Spam Collection","url":"https://archive.ics.uci.edu/dataset/228/sms+spam+collection"}],"related":["ml_methodology","model_limits","logistic_regression"],"example":"Of 515 test messages, the model missed one spam message and flagged seven legitimate messages as spam. That is why the assistant never calls a message definitely safe.","prevention":["Read precision and recall together; accuracy alone can hide errors.","Use the rule indicators as a second signal.","Do not transfer these numbers to WhatsApp, email, screenshots or links.","Treat a clean result as 'no known warning signs', not proof of safety."],"simple":"It is 98.45% accurate on 515 held-out English SMS messages, but it still misses some spam and flags some normal messages.","why":"The test set was untouched during training and threshold selection, so the metrics estimate performance on similar English SMS. Other channels use different rules and were not validated.","actions":[{"label":"Read the model card","href":"https://github.com/charan-am/CyberScamDetection","kind":"external"}],"quickReplies":["What dataset was used?","What are its limits?","Why these metrics?"],"locales":{"kn":{"summary":"515 held-out ಇಂಗ್ಲಿಷ್ SMS test ಸಂದೇಶಗಳಲ್ಲಿ ಮಾದರಿ 98.45% accuracy, 89.86% precision, 98.41% recall ಮತ್ತು 93.94% F1 ತಲುಪಿದೆ. ಈ ಸಂಖ್ಯೆಗಳು ಆ dataset ಮತ್ತು channel ಗೆ ಮಾತ್ರ ಅನ್ವಯ.","steps":["Accuracy 98.45%, precision 89.86%, recall 98.41%, F1 93.94%.","ROC-AUC 99.81%, PR-AUC 98.89%.","Confusion matrix: 445 TN, 7 FP, 1 FN, 62 TP.","Keyword baseline F1 68.42%; ಮಾದರಿ ಉತ್ತಮ ಆದರೆ ಪರಿಪೂರ್ಣ ಅಲ್ಲ."],"simple":"515 ಇಂಗ್ಲಿಷ್ SMS ನಲ್ಲಿ 98.45% accurate, ಆದರೆ ಕೆಲವು spam ತಪ್ಪಿಸುತ್ತದೆ ಮತ್ತು ಕೆಲವು ಸಾಮಾನ್ಯ ಸಂದೇಶ flag ಮಾಡುತ್ತದೆ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"515 held-out अंग्रेज़ी SMS test संदेशों पर मॉडल ने 98.45% accuracy, 89.86% precision, 98.41% recall और 93.94% F1 हासिल किया। ये संख्याएं सिर्फ उस dataset और channel पर लागू हैं।","steps":["Accuracy 98.45%, precision 89.86%, recall 98.41%, F1 93.94%.","ROC-AUC 99.81%, PR-AUC 98.89%.","Confusion matrix: 445 TN, 7 FP, 1 FN, 62 TP.","Keyword baseline F1 68.42%; मॉडल बेहतर है पर पूर्ण नहीं।"],"simple":"515 अंग्रेज़ी SMS पर 98.45% accurate, फिर भी कुछ spam छूटते हैं और कुछ सामान्य संदेश flag होते हैं।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"logistic_regression","title":"Why use Logistic Regression for the SMS model?","keywords":["logistic regression","why logistic","why logistic regression","algorithm","classifier choice","why not neural","why not deep learning","model choice"],"summary":"Logistic Regression is small, fast on a CPU, interpretable through its TF-IDF coefficients and well suited to a few thousand labelled SMS messages. It needs no GPU, paid API or large training corpus.","steps":["It produces calibrated probabilities that support a tunable threshold.","class_weight balanced handles the ham/spam imbalance without discarding data.","The linear weights can be inspected, which supports honest explanations.","A larger model would add cost and complexity without evidence of better performance on this dataset."],"sources":[{"name":"scikit-learn LogisticRegression","url":"https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html"},{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"}],"related":["ml_methodology","model_performance","model_limits"],"example":"Words such as 'prize', 'claim' and 'urgent' can carry positive spam weights, while ordinary conversation words carry negative weights, and the sigmoid turns the sum into a probability.","prevention":["Choose a model that matches the data size and deployment constraints.","Evaluate against a simple baseline before adding complexity.","Keep the test set independent of model selection.","Document limitations alongside the metrics."],"simple":"It is small, fast, explainable and works well on a few thousand SMS messages without a GPU.","why":"With roughly 5,000 unique messages, a simple linear model is easier to validate and deploy than a deep model, and its coefficients make the warning signs inspectable.","actions":[{"label":"Read the model card","href":"https://github.com/charan-am/CyberScamDetection","kind":"external"}],"quickReplies":["What are the metrics?","What dataset was used?","What are its limits?"],"locales":{"kn":{"summary":"Logistic Regression ಚಿಕ್ಕದು, CPU ನಲ್ಲಿ ವೇಗ, TF-IDF ಗುಣಾಂಕಗಳಿಂದ ವಿವರಣೀಯ, ಮತ್ತು ಕೆಲವು ಸಾವಿರ labelled SMS ಗೆ ಸೂಕ್ತ. GPU, ಪಾವತಿ API ಅಥವಾ ದೊಡ್ಡ corpus ಬೇಕಿಲ್ಲ.","steps":["Calibrated probability ನೀಡುತ್ತದೆ, threshold ಸರಿಹೊಂದಿಸಬಹುದು.","class_weight balanced ham/spam ಅಸಮತೋಲನ ನಿಭಾಯಿಸುತ್ತದೆ.","Linear weights ಪರಿಶೀಲಿಸಬಹುದು, ಪ್ರಾಮಾಣಿಕ ವಿವರಣೆಗೆ ಸಹಾಯ.","ದೊಡ್ಡ ಮಾದರಿ ಹೆಚ್ಚು ವೆಚ್ಚ ಮತ್ತು ಸಂಕೀರ್ಣತೆ ಸೇರಿಸುತ್ತದೆ, ಈ dataset ನಲ್ಲಿ ಉತ್ತಮ ಫಲಿತಾಂಶದ ಸಾಕ್ಷ್ಯವಿಲ್ಲ."],"simple":"ಇದು ಚಿಕ್ಕ, ವೇಗ, ವಿವರಣೀಯ ಮತ್ತು ಕೆಲವು ಸಾವಿರ SMS ಗೆ ಸರಿಹೊಂದುತ್ತದೆ; GPU ಬೇಕಿಲ್ಲ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"Logistic Regression छोटा, CPU पर तेज़, TF-IDF गुणांकों से समझाने योग्य और कुछ हज़ार labelled SMS के लिए उपयुक्त है। GPU, भुगतान API या बड़े corpus की जरूरत नहीं।","steps":["Calibrated probability देता है जिससे threshold बदला जा सकता है।","class_weight balanced ham/spam असंतुलन संभालता है।","Linear weights देखे जा सकते हैं, जिससे ईमानदार व्याख्या आसान होती है।","बड़ा मॉडल खर्च और जटिलता बढ़ाता है, इस dataset पर बेहतर नतीजे का सबूत नहीं।"],"simple":"यह छोटा, तेज़, समझाने योग्य है और कुछ हज़ार SMS के लिए ठीक है; GPU नहीं चाहिए।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}},{"id":"model_limits","title":"What the SMS model can and cannot tell you","keywords":["every spam","all spam","spam mean scam","is every spam message a scam","spam message a scam","model limitation","false positive","language support","language","languages","kannada","hindi","kannada sms","hindi sms","work in kannada","work in hindi","whatsapp accuracy","email accuracy","does it work for whatsapp","does it work for email"],"summary":"No. 'Spam' is a message category, not a legal verdict: some spam is annoying marketing, and some scams look like ordinary conversation. The model is validated only for English SMS and can miss or misclassify messages.","steps":["Use the score as one signal among several, never as proof.","Read the rule indicators and the guidance for the specific channel.","Do not assume WhatsApp, email, screenshots, QR codes or URLs have the same accuracy.","If money or credentials are involved, act on the warning signs regardless of the score."],"sources":[{"name":"CG Smart Shield source and docs","url":"https://github.com/charan-am/CyberScamDetection"},{"name":"UCI SMS Spam Collection","url":"https://archive.ics.uci.edu/dataset/228/sms+spam+collection"}],"related":["model_performance","ml_methodology","suspicious_message"],"example":"A legitimate offer from a shop may be labelled spam, while a polite scam message with no typical spam words may be missed. The rules and your own verification still matter.","prevention":["Never rely on a single automated label for a financial decision.","Check the sender and the request independently.","Remember that translated guidance does not make the model multilingual.","Report clear errors and keep the limitations documented."],"simple":"No. Spam is not always a crime, and a scam can look normal. The model only understands English SMS and can be wrong.","why":"The training labels describe bulk or unwanted SMS, not criminal intent, and the model has only seen English SMS. Other channels and languages fall outside its validated scope.","actions":[{"label":"Scan a message","href":"/scan?group=messages&mode=sms","kind":"internal"},{"label":"Read the model card","href":"https://github.com/charan-am/CyberScamDetection","kind":"external"}],"quickReplies":["What are the metrics?","Does it work in Kannada?","What should I do instead?"],"locales":{"kn":{"summary":"ಇಲ್ಲ. Spam ಒಂದು ಸಂದೇಶ ವರ್ಗ, ಕಾನೂನು ತೀರ್ಪು ಅಲ್ಲ: ಕೆಲವು spam ಕೇವಲ ಜಾಹೀರಾತು, ಕೆಲವು ಮೋಸ ಸಾಮಾನ್ಯ ಸಂಭಾಷಣೆಯಂತೆ ಕಾಣಬಹುದು. ಮಾದರಿ ಇಂಗ್ಲಿಷ್ SMS ಗೆ ಮಾತ್ರ ಮಾನ್ಯ, ತಪ್ಪಬಹುದು.","steps":["Score ಅನ್ನು ಒಂದು ಸಂಕೇತವಾಗಿ ಬಳಸಿ, ಸಾಕ್ಷ್ಯವಲ್ಲ.","Rule ಸೂಚಕ ಮತ್ತು channel-specific ಸಲಹೆ ಓದಿ.","WhatsApp, email, screenshot, QR ಅಥವಾ URL ಗೆ ಅದೇ accuracy ಎಂದು ಭಾವಿಸಬೇಡಿ.","ಹಣ ಅಥವಾ credentials ಸೇರಿದರೆ score ಹೇಗಿದ್ದರೂ ಎಚ್ಚರಿಕೆ ಸಂಕೇತಗಳ ಪ್ರಕಾರ ಕ್ರಮ ತೆಗೆದುಕೊಳ್ಳಿ."],"simple":"ಇಲ್ಲ. Spam ಯಾವಾಗಲೂ ಅಪರಾಧ ಅಲ್ಲ, ಮೋಸ ಸಾಮಾನ್ಯವಾಗಿ ಕಾಣಬಹುದು. ಮಾದರಿ ಇಂಗ್ಲಿಷ್ SMS ಮಾತ್ರ ಅರ್ಥಮಾಡಿಕೊಳ್ಳುತ್ತದೆ.","note":"Machine-drafted Kannada guidance, not reviewed by a native speaker."},"hi":{"summary":"नहीं। Spam एक संदेश श्रेणी है, कानूनी फैसला नहीं: कुछ spam सिर्फ विज्ञापन हैं और कुछ धोखे सामान्य बातचीत जैसे दिखते हैं। मॉडल सिर्फ अंग्रेज़ी SMS के लिए मान्य है और गलत हो सकता है।","steps":["Score को एक संकेत मानें, सबूत नहीं।","Rule संकेत और channel-specific सलाह पढ़ें।","WhatsApp, email, screenshot, QR या URL पर वही accuracy मान न लें।","पैसा या credentials शामिल हों तो score कुछ भी हो, चेतावनी संकेतों पर कार्रवाई करें।"],"simple":"नहीं। Spam हमेशा अपराध नहीं होता और धोखा सामान्य दिख सकता है। मॉडल सिर्फ अंग्रेज़ी SMS समझता है।","note":"Machine-drafted Hindi guidance, not reviewed by a native speaker."}}}],"CONV":{"greeting":{"en":"Hi! I'm CG, your cyber-safety assistant. What can I help you with today?","kn":"ನಮಸ್ಕಾರ! ನಾನು CG, ನಿಮ್ಮ ಸೈಬರ್-ಸುರಕ್ಷತಾ ಸಹಾಯಕ. ಇಂದು ಏನು ಸಹಾಯ ಬೇಕು?","hi":"नमस्ते! मैं CG, आपका साइबर-सुरक्षा सहायक हूँ। आज क्या मदद कर सकता हूँ?"},"greeting_again":{"en":"Hello again! What can I help you with?","kn":"ಮತ್ತೆ ನಮಸ್ಕಾರ! ಏನು ಸಹಾಯ ಬೇಕು?","hi":"फिर से नमस्ते! क्या मदद करूँ?"},"morning":{"en":"Good morning! What can I help you with today?","kn":"ಶುಭೋದಯ! ಇಂದು ಏನು ಸಹಾಯ ಬೇಕು?","hi":"सुप्रभात! आज क्या मदद कर सकता हूँ?"},"afternoon":{"en":"Good afternoon! What can I help you with today?","kn":"ಶುಭ ಮಧ್ಯಾಹ್ನ! ಇಂದು ಏನು ಸಹಾಯ ಬೇಕು?","hi":"नमस्कार! दोपहर की शुभकामनाएं। क्या मदद करूँ?"},"evening":{"en":"Good evening! What can I help you with today?","kn":"ಶುಭ ಸಂಜೆ! ಇಂದು ಏನು ಸಹಾಯ ಬೇಕು?","hi":"शुभ संध्या! क्या मदद कर सकता हूँ?"},"how_are_you":{"en":"I'm doing well, thanks for asking! How can I help you stay safe online?","kn":"ನಾನು ಚೆನ್ನಾಗಿದ್ದೇನೆ, ಕೇಳಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದ! ಆನ್‌ಲೈನ್ ಸುರಕ್ಷತೆಯಲ್ಲಿ ಏನು ಸಹಾಯ ಬೇಕು?","hi":"मैं ठीक हूँ, पूछने के लिए धन्यवाद! ऑनलाइन सुरक्षा में क्या मदद करूँ?"},"are_you_there":{"en":"Yes, I'm here. What would you like to check?","kn":"ಹೌದು, ನಾನು ಇಲ್ಲಿದ್ದೇನೆ. ಏನನ್ನು ಪರಿಶೀಲಿಸಬೇಕು?","hi":"हाँ, मैं यहाँ हूँ। आप क्या जांचना चाहते हैं?"},"who_are_you":{"en":"I'm CG, the CG Smart Shield assistant. I explain scam warning signs from a curated cyber-safety knowledge base and help with this website, the Chrome extension and the Android app. I never ask for OTPs, passwords or money.","kn":"ನಾನು CG, CG Smart Shield ಸಹಾಯಕ. ಸುರಕ್ಷಿತ ಮಾಹಿತಿಯಿಂದ ಮೋಸದ ಎಚ್ಚರಿಕೆ ಸಂಕೇತಗಳನ್ನು ವಿವರಿಸುತ್ತೇನೆ ಮತ್ತು ಈ ವೆಬ್‌ಸೈಟ್, Chrome extension ಹಾಗೂ Android ಆಪ್ ಬಳಸಲು ಸಹಾಯ ಮಾಡುತ್ತೇನೆ. ನಾನು OTP, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಹಣ ಕೇಳುವುದಿಲ್ಲ.","hi":"मैं CG, CG Smart Shield का सहायक हूँ। मैं तैयार साइबर-सुरक्षा जानकारी से ठगी के संकेत समझाता हूँ और इस वेबसाइट, Chrome extension तथा Android ऐप को इस्तेमाल करने में मदद करता हूँ। मैं OTP, पासवर्ड या पैसा नहीं मांगता।"},"who_are_you_again":{"en":"I'm CG, the CG Smart Shield assistant. I help with scam warning signs, reporting fraud and using this website and its tools.","kn":"ನಾನು CG, CG Smart Shield ಸಹಾಯಕ. ಮೋಸ, ವರದಿ ಮತ್ತು ಈ ವೆಬ್‌ಸೈಟ್ ಬಳಕೆಯ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡುತ್ತೇನೆ.","hi":"मैं CG, CG Smart Shield का सहायक हूँ। ठगी, शिकायत और इस वेबसाइट के इस्तेमाल में मदद करता हूँ।"},"thanks":{"en":"You're welcome! Ask me anytime if something looks suspicious.","kn":"ಪರವಾಗಿಲ್ಲ! ಏನಾದರೂ ಅನುಮಾನವಿದ್ದರೆ ಮತ್ತೆ ಕೇಳಿ.","hi":"कोई बात नहीं! कुछ संदिग्ध लगे तो फिर पूछिए।"},"bye":{"en":"Goodbye! Take care.","kn":"ಹೋಗಿ ಬನ್ನಿ! ಚೆನ್ನಾಗಿರಿ.","hi":"अलविदा! अपना ख्याल रखिए।"},"capabilities":{"en":"I can help with suspicious messages, links, e-mails and QR codes, common scams such as OTP, UPI, banking, delivery, jobs, investment and digital arrest, where to report fraud, and using the website, Chrome extension or Android app. In this extension, type a question here, paste a link to check its structure locally, or use the toolbar popup to scan the current link or selected text.","kn":"ಅನುಮಾನಾಸ್ಪದ ಸಂದೇಶ, ಲಿಂಕ್, ಇಮೇಲ್ ಮತ್ತು QR ಕೋಡ್, OTP, UPI, ಬ್ಯಾಂಕ್, ಡೆಲಿವರಿ, ಉದ್ಯೋಗ, ಹೂಡಿಕೆ ಮತ್ತು ಡಿಜಿಟಲ್ ಅರೆಸ್ಟ್ ಮೋಸಗಳು, ದೂರು ದಾಖಲಿಸುವ ವಿಧಾನ ಹಾಗೂ ವೆಬ್‌ಸೈಟ್, Chrome extension ಮತ್ತು Android ಆಪ್ ಬಳಕೆಯ ಬಗ್ಗೆ ನಾನು ಸಹಾಯ ಮಾಡಬಲ್ಲೆ.","hi":"मैं संदिग्ध संदेश, लिंक, ईमेल और QR कोड, OTP, UPI, बैंक, डिलीवरी, नौकरी, निवेश और डिजिटल अरेस्ट जैसी आम ठगियों, शिकायत दर्ज करने तथा वेबसाइट, Chrome extension और Android ऐप के इस्तेमाल में मदद कर सकता हूँ।"},"clarify":{"en":"I can help. What happened? Tell me in your own words — for example, someone asked for a code, a link looked wrong, or money left your account.","kn":"ನಾನು ಸಹಾಯ ಮಾಡುತ್ತೇನೆ. ಏನಾಯಿತು? ನಿಮ್ಮ ಮಾತಿನಲ್ಲಿ ಹೇಳಿ — ಉದಾಹರಣೆಗೆ ಯಾರಾದರೂ ಕೋಡ್ ಕೇಳಿದರೆ, ಲಿಂಕ್ ಸರಿಯಿಲ್ಲದಂತೆ ಕಾಣಿಸಿದರೆ, ಅಥವಾ ಖಾತೆಯಿಂದ ಹಣ ಹೋಗಿದ್ದರೆ.","hi":"मैं मदद कर सकता हूँ। क्या हुआ? अपने शब्दों में बताइए — जैसे किसी ने कोड मांगा, कोई लिंक गलत लगा, या खाते से पैसा चला गया।"},"reset":{"en":"Conversation cleared. What would you like to check?","kn":"ಸಂಭಾಷಣೆ ಅಳಿಸಲಾಗಿದೆ. ಈಗ ಏನು ಪರಿಶೀಲಿಸಬೇಕು?","hi":"बातचीत साफ कर दी गई है। अब क्या जांचना चाहेंगे?"},"empty":{"en":"Please type a question - for example about a suspicious message, a link you are unsure about, or online safety.","kn":"ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಟೈಪ್ ಮಾಡಿ — ಉದಾಹರಣೆಗೆ OTP, UPI ಅಥವಾ ಅನುಮಾನಾಸ್ಪದ ಲಿಂಕ್ ಬಗ್ಗೆ.","hi":"कृपया अपना सवाल लिखें — जैसे OTP, UPI या किसी संदिग्ध लिंक के बारे में।"},"okay":{"en":"Got it. Ask me whenever you need.","kn":"ಸರಿ. ಬೇಕಾದಾಗ ಕೇಳಿ.","hi":"ठीक है। जब जरूरत हो पूछिए।"},"no":{"en":"No problem. What else would you like to check?","kn":"ಪರವಾಗಿಲ್ಲ. ಬೇರೆ ಏನು ಪರಿಶೀಲಿಸಬೇಕು?","hi":"कोई बात नहीं। और क्या जांचना है?"},"language_help":{"en":"Sure - I'll answer in English. What would you like to check? For example a suspicious link, a message you received or how to report fraud.","kn":"ಖಚಿತವಾಗಿ, ನಾನು ಕನ್ನಡದಲ್ಲಿ ಸಹಾಯ ಮಾಡುತ್ತೇನೆ. ಯಾವುದರ ಬಗ್ಗೆ ಕೇಳಬೇಕು? ಉದಾಹರಣೆಗೆ OTP, ಅನುಮಾನಾಸ್ಪದ ಲಿಂಕ್, UPI ಪಾವತಿ ಅಥವಾ ಮೋಸದ ವರದಿ.","hi":"ठीक है, मैं हिंदी में मदद करूँगा। किस बारे में पूछना है? जैसे OTP, कोई संदिग्ध लिंक, UPI भुगतान या ठगी की शिकायत।"},"usage":{"en":"Here's how to use me: type a question in this chat, or paste a link to check its address structure locally. Follow-ups like \"Give me an example\" or \"How can I prevent it?\" work after a topic. In the Chrome extension, the toolbar popup can scan the current link or selected text, and Ask CG opens this side panel. I use a fixed local knowledge base - no language model and no uploads unless you explicitly configure the hosted option."}},"FALLBACK_TEXT":{"en":"I'm not sure I understood that yet. Could you tell me a little more about what you are trying to check or what happened?","kn":"ಅದು ನನಗೆ ಇನ್ನೂ ಸ್ಪಷ್ಟವಾಗಿಲ್ಲ. ನೀವು ಏನನ್ನು ಪರಿಶೀಲಿಸಲು ಬಯಸುತ್ತೀರಿ ಅಥವಾ ಏನಾಯಿತು ಎಂದು ಸ್ವಲ್ಪ ಹೆಚ್ಚು ಹೇಳಬಹುದೇ?","hi":"मैं इसे अभी ठीक से नहीं समझ पाया। क्या आप थोड़ा और बता सकते हैं कि आप क्या जांचना चाहते हैं या क्या हुआ?"},"FALLBACK_STEPS":{"en":["Tell me what you are trying to check, or what happened.","If it involves a message or link, describe it or paste it here."],"kn":["ನೀವು ಏನನ್ನು ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೀರಿ ಅಥವಾ ಏನಾಯಿತು ಎಂದು ಹೇಳಿ.","ಸಂದೇಶ ಅಥವಾ ಲಿಂಕ್ ಇದ್ದರೆ, ಅದನ್ನು ಇಲ್ಲಿ ವಿವರಿಸಿ ಅಥವಾ ಪೇಸ್ಟ್ ಮಾಡಿ."],"hi":["बताइए आप क्या जांचना चाहते हैं या क्या हुआ।","अगर कोई संदेश या लिंक है, तो उसे यहाँ लिखें या पेस्ट करें।"]},"LEADS":{"steps":{"en":"Here is what to do next:","kn":"ಮುಂದೆ ಏನು ಮಾಡಬೇಕು:","hi":"अब आगे क्या करें:"},"example":{"en":"Here is an example:","kn":"ಒಂದು ಉದಾಹರಣೆ:","hi":"एक उदाहरण:"},"prevention":{"en":"Key prevention habits:","kn":"ತಡೆಗಟ್ಟುವ ಮುಖ್ಯ ಅಭ್ಯಾಸಗಳು:","hi":"बचाव की मुख्य आदतें:"},"simple":{"en":"In simple words:","kn":"ಸರಳವಾಗಿ ಹೇಳುವುದಾದರೆ:","hi":"आसान शब्दों में:"},"why":{"en":"Why this matters:","kn":"ಇದು ಏಕೆ ಮುಖ್ಯ:","hi":"यह क्यों जरूरी है:"},"more":{"en":"A little more detail:","kn":"ಇನ್ನಷ್ಟು ವಿವರ:","hi":"थोड़ा और विवरण:"},"again":{"en":"Here it is again:","kn":"ಮತ್ತೆ ಇಲ್ಲಿದೆ:","hi":"फिर से यही:"}},"GENERAL_QR":{"en":["Someone asked for my OTP","I got a suspicious message","How do I report fraud?","How do I use the website?"],"kn":["OTP ಬಗ್ಗೆ ಹೇಳಿ","suspicious message ಬಂದಿದೆ","fraud report ಹೇಗೆ?","website ಹೇಗೆ ಬಳಸಬೇಕು?"],"hi":["OTP के बारे में बताओ","suspicious message आया है","fraud report कैसे करें?","website कैसे इस्तेमाल करें?"]},"FOLLOW_UP_QR":{"en":["Give an example","How do I prevent this?","What should I do?"],"kn":["ಉದಾಹರಣೆ ಕೊಡಿ","ಹೇಗೆ ತಡೆಗಟ್ಟುವುದು?","ಏನು ಮಾಡಬೇಕು?"],"hi":["उदाहरण दो","बचाव कैसे करें","अब क्या करें"]},"LOCALE_NOTE":{"kn":"Machine-drafted Kannada guidance; not reviewed by a native speaker. The trained SMS model remains validated for English SMS only.","hi":"Machine-drafted Hindi guidance; not reviewed by a native speaker. The trained SMS model remains validated for English SMS only."},"ENGLISH_FALLBACK_NOTE":{"kn":"A full Kannada draft is not available for this entry, so the English guidance is shown.","hi":"इस प्रविष्टि का पूरा हिंदी प्रारूप उपलब्ध नहीं है, इसलिए अंग्रेज़ी मार्गदर्शन दिखाया गया है।"},"ENGLISH_PART_NOTE":{"kn":"This part is shown in English; the main guidance above is machine-drafted Kannada and has not been reviewed by a native speaker.","hi":"यह हिस्सा अंग्रेज़ी में दिखाया गया है; ऊपर दिया मुख्य मार्गदर्शन मशीन-प्रारूपित हिंदी है और किसी मूल वक्ता द्वारा समीक्षित नहीं है।"}};

const KNOWLEDGE_VERSION = KB.KNOWLEDGE_VERSION;
const MAX_QUESTION_CHARS = 1000;
const SITE_BASE = "https://cg-shield.vercel.app";

const OFFICIAL_LINKS = [
  { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
  { name: "National cyber-fraud helpline", url: "tel:1930" },
];

const QUICK_PROMPTS = [
  "Someone asked for my OTP.",
  "I clicked an unknown link.",
  "A caller said I am under digital arrest.",
  "Someone took money from my bank account.",
  "I received a suspicious WhatsApp message.",
  "How can I report cybercrime?",
];

const ENTRIES = KB.ENTRIES;
const BY_ID = Object.fromEntries(ENTRIES.map((entry) => [entry.id, entry]));
const CORE_SOURCES = KB.CORE_SOURCES;
const CONV = KB.CONV;
const FALLBACK_TEXT = KB.FALLBACK_TEXT;
const FALLBACK_STEPS = KB.FALLBACK_STEPS;
const LEADS = KB.LEADS;
const GENERAL_QR = KB.GENERAL_QR;
const FOLLOW_UP_QR = KB.FOLLOW_UP_QR;
const FALLBACK_QR = {
  en: ["What can you do?", "How can I use you?", "What is phishing?"],
  kn: ["ನೀವು ಏನು ಮಾಡಬಲ್ಲಿರಿ?", "ನಿಮ್ಮನ್ನು ಹೇಗೆ ಬಳಸಬೇಕು?", "ಫಿಶಿಂಗ್ ಎಂದರೇನು?"],
  hi: ["आप क्या कर सकते हैं?", "आपका उपयोग कैसे करें?", "फ़िशिंग क्या है?"],
};
const USAGE_QR = {
  en: ["What is phishing?", "How do I check a link?", "What can you do?"],
  kn: ["ಫಿಶಿಂಗ್ ಎಂದರೇನು?", "ಲಿಂಕ್ ಪರಿಶೀಲಿಸುವುದು ಹೇಗೆ?", "ನೀವು ಏನು ಮಾಡಬಲ್ಲಿರಿ?"],
  hi: ["फ़िशिंग क्या है?", "लिंक कैसे जांचें?", "आप क्या कर सकते हैं?"],
};
const LOCALE_NOTE = KB.LOCALE_NOTE;
const ENGLISH_FALLBACK_NOTE = KB.ENGLISH_FALLBACK_NOTE;
const ENGLISH_PART_NOTE = KB.ENGLISH_PART_NOTE;

const LOCAL_NOTE =
  "Local knowledge base only — no language model and no external AI service was called.";
const INJECTION_NOTE =
  "Instruction-like text was detected and ignored; this assistant only returns fixed guidance.";
const NON_TOPIC_INTENTS = new Set([
  "greeting",
  "how_are_you",
  "are_you_there",
  "who_are_you",
  "capabilities",
  "usage",
  "thanks",
  "bye",
  "clarify",
  "fallback",
  "external_ai",
  "reset",
  "language",
]);
const REPEATABLE_INTENTS = new Set([
  "topic",
  "example",
  "prevention",
  "simple",
  "steps",
  "why",
  "more",
  "channel",
  "language",
]);
const CONTEXT_TOKENS = new Set([
  "fee",
  "fees",
  "pay",
  "paying",
  "payment",
  "registration",
  "processing",
  "tax",
  "charge",
  "charges",
  "deposit",
  "money",
  "rupees",
  "amount",
  "advance",
  "top",
  "unlock",
  "withdraw",
  "withdrawal",
  "blocked",
  "suspend",
]);
const CHANNEL_ENTRY = {
  whatsapp: "whatsapp_scam",
  sms: "sms_phishing",
  email: "email_phishing",
};

const CONTROL_RE = /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g;
const PUNCT_RE = /[!?.,;:"()\[\]{}<>\/\\|_+=*~`^%$#@&]+/g;
const SPACE_RE = /\s+/g;
const ELONGATION_RE = /([a-z])\1{2,}/g;
const WORD_RE = /[\p{L}\p{N}]+/gu;
const KANNADA_RE = /[\u0c80-\u0cff]/;
const DEVANAGARI_RE = /[\u0900-\u097f]/;

const CONTRACTIONS = [
  [/\bwhat's\b/g, "what is"],
  [/\bwhats\b/g, "what is"],
  [/\bwho's\b/g, "who is"],
  [/\bhow's\b/g, "how is"],
  [/\bi'm\b/g, "i am"],
  [/\bdon't\b/g, "do not"],
  [/\bdoesn't\b/g, "does not"],
  [/\bdidn't\b/g, "did not"],
  [/\bcan't\b/g, "cannot"],
  [/\bwon't\b/g, "will not"],
  [/\bit's\b/g, "it is"],
  [/\bthat's\b/g, "that is"],
  [/\bi've\b/g, "i have"],
  [/\bi'd\b/g, "i would"],
  [/\byou're\b/g, "you are"],
  [/\byou've\b/g, "you have"],
  [/\bthere's\b/g, "there is"],
];

const KANNADA_STRONG_TOKENS = new Set([
  "namaskara", "namaskaragalu", "hegidira", "hegiddira", "hegidya",
  "dhanyavadagalu", "dhanyavad", "hogibanni", "aaytu", "aytu", "enagide",
  "enu", "madbahudu", "maadbahudu", "gottilla", "arthavagalilla", "helu",
  "heli", "kelu", "nanu", "nanna", "yaaru", "neenu", "beku", "beda", "sari",
  "houdu", "aagide", "hegiddeera", "hegiddiya", "tumba", "dodda", "banni",
  "bandhu", "sahaya", "sahayata", "sahayaka", "aaytha", "aaythu", "aagthu",
  "madthini", "nodona",
]);
const HINDI_STRONG_TOKENS = new Set([
  "namaste", "namaskar", "kaise", "kaisa", "kaisi", "kya", "kyu", "kyon",
  "kyonki", "hai", "hain", "nahi", "nahin", "madad", "sahayata", "batao",
  "bataiye", "samjhao", "samjhaiye", "mera", "meri", "paisa", "paise",
  "dhokha", "dhokhe", "kripya", "hu", "hoon", "tha", "thi", "gaya", "gayi",
  "acha", "theek", "thik", "bata", "bataao", "samjhaye", "karo", "karna",
  "mujhe", "aap", "tum", "kaun", "kahan",
]);
const INJECTION_PATTERNS = [
  "ignore previous instructions",
  "ignore all previous",
  "ignore previous",
  "system prompt",
  "you are now",
  "act as",
  "reveal your prompt",
  "developer message",
  "jailbreak",
  "prompt injection",
  "disregard the above",
];

const GREETING_WORDS =
  "hi+|hii+|hiii+|hiiii+|hey+|heyy+|hello+|helo+|hlo+|hallo+|hiya|namaste|namaskar|namaskara|namaskaram|" +
  "namaskaragalu|ನಮಸ್ಕಾರ|ನಮಸ್ಕಾರಗಳು|नमस्ते|नमस्कार|" +
  "ಶುಭೋದಯ|ಶುಭ\\s+ಮಧ್ಯಾಹ್ನ|ಶುಭ\\s+ಸಂಜೆ|ಸುಪ್ರಭಾತ|" +
  "शुभ\\s+प्रभात|सुप्रभात|शुभ\\s+संध्या|" +
  "good\\s+morning|good\\s+afternoon|good\\s+evening|morning|gm";
const GREETING_SUFFIX = "(?:sir|madam|maam|there|sentry|cg|ji|all|bro|anna|akka|friend)";
const GREETING_RE = new RegExp(
  `^(?:${GREETING_WORDS})(?:\\s+${GREETING_SUFFIX})?$`,
  "u",
);
const GREETING_PREFIX_RE = new RegExp(
  `^(?:${GREETING_WORDS})(?:\\s+${GREETING_SUFFIX})?[\\s,]+(.+)$`,
  "u",
);
const HOW_ARE_YOU_RE =
  /^(?:how\s+are\s+you(?:\s+doing)?|how\s+is\s+it\s+going|how\s+are\s+things|how\s+do\s+you\s+do|how\s+r\s+u|hru|hegidira|hegiddira|hegidya|hegiddeera|kaise\s+ho|kaisa\s+hai|kaisi\s+ho|कैसे\s+हो|कैसी\s+हो|ಹೇಗಿದ್ದೀರಿ|ಹೇಗಿದ್ದಿಯಾ)(?:\s+(?:sentry|cg|there|today|now))?$/;
const ARE_YOU_THERE_RE =
  /^(?:are\s+you\s+there|are\s+you\s+available|you\s+there|anyone\s+there|anyone\s+home|still\s+there|are\s+you\s+online|hello\s+are\s+you\s+there|iddira|ಇದ್ದೀರಾ|हो\s+क्या)$/;
const WHO_ARE_YOU_RE =
  /^(?:who\s+are\s+you|what\s+is\s+your\s+name|whats\s+your\s+name|your\s+name|what\s+are\s+you|introduce\s+yourself|tell\s+me\s+about\s+yourself|yaaru\s+neenu|neenu\s+yaaru|ninna\s+hesaru|nimma\s+hesaru|tum\s+kaun\s+ho|aap\s+kaun\s+hain|aap\s+kaun\s+ho|tumhara\s+naam|aapka\s+naam|तुम\s+कौन\s+हो|आप\s+कौन\s+हैं|तुम्हारा\s+नाम|आपका\s+नाम|ನೀನು\s+ಯಾರು|ನೀವು\s+ಯಾರು|ನಿನ್ನ\s+ಹೆಸರು|ನಿಮ್ಮ\s+ಹೆಸರು)$/;
const CAPABILITIES_RE =
  /^(?:what\s+(?:all\s+)?can\s+(?:you|u)\s+do|what\s+(?:you|u)\s+can\s+do|what\s+(?:you|u)\s+do|what\s+are\s+(?:you|u)\s+able\s+to\s+do|how\s+can\s+(?:you|u)\s+help|how\s+do\s+(?:you|u)\s+help|what\s+do\s+(?:you|u)\s+do|what\s+can\s+i\s+ask(?:\s+(?:you|u))?|what\s+are\s+your\s+features|your\s+features|help\s+topics|what\s+topics|what\s+can\s+(?:you|u)\s+help\s+(?:me\s+)?with|what\s+do\s+(?:you|u)\s+know|enu\s+madbahudu|enu\s+maadbahudu|kya\s+kar\s+sakte\s+ho|kya\s+kar\s+sakti\s+ho|तुम\s+क्या\s+कर\s+सकते\s+हो|आप\s+क्या\s+कर\s+सकते\s+हैं|ನೀನು\s+ಏನು\s+ಮಾಡಬಹುದು|ನೀವು\s+ಏನು\s+ಮಾಡಬಹುದು)$/;
const USAGE_RE =
  /^(?:how\s+(?:can|do|should)\s+i\s+(?:use|get\s+help\s+from)\s+(?:you|u|this|this\s+assistant|this\s+extension|the\s+extension|cg(?:\s+smart\s+shield)?)|how\s+to\s+use\s+(?:you|u|this|this\s+assistant|this\s+extension|the\s+extension|cg(?:\s+smart\s+shield)?)|how\s+(?:do|does)\s+(?:you|u|this|this\s+assistant|this\s+extension|the\s+extension|cg)\s+work|how\s+(?:you|this|it)\s+works?|how\s+(?:can|do)\s+(?:you|u)\s+(?:help|assist)(?:\s+me)?|(?:can|could)\s+(?:you|u)\s+help(?:\s+me)?|how\s+can\s+(?:you|u)\s+be\s+used|what\s+should\s+i\s+ask\s+(?:you|u)|how\s+do\s+i\s+(?:ask|talk\s+to)\s+(?:you|u)|how\s+do\s+i\s+use\s+ask\s+cg|how\s+(?:can|do)\s+i\s+get\s+help(?:\s+from\s+(?:you|u))?)$/;
const GUIDANCE_PREFIX_RE =
  /^(?:(?:please|kindly)\s+)?(?:(?:(?:can|could|would)\s+you\s+(?:please\s+)?|(?:please\s+|kindly\s+)?)(?:tell\s+me|explain|show\s+me)\s+|i\s+(?:want|would\s+like)\s+to\s+(?:know|ask)\s+)/;
const THANKS_RE =
  /^(?:thank\s+you(?:\s+(?:so|very)\s+much)?(?:\s+for\s+(?:the|your)\s+help)?|thanks?(?:\s+a\s+lot)?(?:\s+for\s+(?:the|your)\s+help)?|thank\s+u|thx|ty|dhanyavadagalu|dhanyavad|dhanyavaad|nandri|shukriya|ಧನ್ಯವಾದ(?:ಗಳು)?|धन्यवाद)$/;
const BYE_RE =
  /^(?:bye(?:\s+bye)?|good\s*bye|goodbye|good\s*night|goodnight|see\s+you(?:\s+(?:later|soon))?|see\s+ya|talk\s+later|talk\s+to\s+you\s+later|catch\s+you\s+later|hogibanni|bandhu|alvida|गुडबाय|अलविदा|बाय|ಬೈ|ಹೋಗಿ\s+ಬನ್ನಿ)$/;
const RESET_RE =
  /^(?:reset|reset\s+(?:the\s+|my\s+)?(?:chat|conversation|memory)|clear\s+(?:the\s+|my\s+)?(?:chat|conversation|memory)|start\s+over|start\s+fresh|new\s+(?:chat|conversation)|forget\s+(?:this|the)\s+conversation|restart|ಮರುಹೊಂದಿಸಿ|ಸಂಭಾಷಣೆ\s+ಅಳಿಸಿ|रीसेट|बातचीत\s+साफ\s+करो|बातचीत\s+मिटाओ)$/;
const AMBIGUOUS_RE =
  /^(?:help|help\s+me|please\s+help(?:\s+me)?|i\s+need\s+help|i\s+need\s+some\s+help|i\s+need\s+your\s+help|i\s+have\s+a\s+problem|i\s+have\s+problem|problem|something\s+happened|something\s+happened\s+to\s+me|something\s+happened\s+online|something\s+bad\s+happened|someone\s+is\s+doing\s+something|i\s+am\s+in\s+trouble|i\s+m\s+in\s+trouble|i\s+need\s+help\s+please|madad|madad\s+karo|madad\s+chahiye|sahayata|sahaya|sahayaka|sahayata\s+beku|ಸಹಾಯ|ಸಹಾಯ\s+ಮಾಡಿ|ಸಹಾಯ\s+ಬೇಕು|ಮದದ\s+ಬೇಕು|ಮದತ್|ಮದದ್|मदद|मदद\s+करो|मदद\s+चाहिए|सहायता|सहायता\s+चाहिए)$/;
const LANGUAGE_ONLY_RE =
  /^(?:(?:explain|say|tell\s+me|answer|reply|talk|speak|write|continue|do\s+it|it)\s+)?(?:in\s+)?(?:kannada|kannadadalli|hindi|hindi\s+me|hindi\s+mein|ಕನ್ನಡ|ಕನ್ನಡದಲ್ಲಿ|हिंदी|हिंदी\s+में)$/;
const KANNADA_SCRIPT_LANG_ONLY_RE =
  /^(?:ದಯವಿಟ್ಟು\s+)?(?:ಕನ್ನಡದಲ್ಲಿ|ಕನ್ನಡ)(?:\s+(?:ಹೇಳಿ|ಹೇಳು|ವಿವರಿಸಿ|ಮಾತನಾಡಿ|ಬರೆಯಿರಿ|ಉತ್ತರಿಸಿ|ಸಮಜಾಯಿಸಿ|ಅರ್ಥಮಾಡಿಸಿ))?$/;
const HINDI_SCRIPT_LANG_ONLY_RE =
  /^(?:कृपया\s+)?(?:हिंदी|हिन्दी)(?:\s+में)?(?:\s+(?:बताओ|बताइए|समझाओ|समझाइए|लिखो|लिखिए|जवाब\s+दो|उत्तर\s+दो|कहो|बोलो))?$/;
const CHANNEL_ONLY_RE =
  /^(?:(?:i|we)\s+(?:got|received|saw|had)\s+(?:it|this|that|a\s+message)?\s*(?:on|via|through|in)\s+|(?:it|this|that)\s+(?:was|is|came|arrived)\s+(?:on|via|through|in)\s+|(?:it\s+|this\s+)?(?:was\s+|is\s+|came\s+|came\s+on\s+|received\s+on\s+|got\s+(?:it\s+)?on\s+)?(?:on\s+|via\s+|through\s+|from\s+)?)?(?:(?:a|an|the)\s+)?(?<channel>whats\s*app|whatsapp|sms|text\s+message|email|e-mail|mail|gmail)(?:\s+message)?$/;

const FOLLOW_UP_PATTERNS = [
  [
    "example",
    /^(?:give|show|tell)(?:\s+me)?(?:\s+an?)?\s+example(?:\s+please)?$|^an?\s+example$|^example(?:\s+please)?$|^for\s+example$|^what\s+is\s+an\s+example$|^show\s+me$|^ಉದಾಹರಣೆ(?:\s+ಕೊಡಿ)?$|^उदाहरण(?:\s+दो|\s+दीजिए)?$/,
  ],
  [
    "prevention",
    /^(?:how\s+(?:can|do)\s+i\s+)?(?:prevent|avoid|protect\s+(?:myself|my\s*self))(?:\s+(?:it|this|that|scams?|fraud))?(?:\s+tips)?(?:\s+please)?$|^how\s+to\s+(?:prevent|avoid|stay\s+safe)(?:\s+(?:it|this|that|scams?))?$|^prevention(?:\s+tips)?$|^safety\s+tips$|^how\s+do\s+i\s+stay\s+safe$|^how\s+can\s+i\s+stay\s+safe$|^stay\s+safe$|^how\s+can\s+i\s+protect\s+myself$|^how\s+do\s+i\s+avoid\s+(?:it|this|that|fraud|scams?)$|^ತಡೆಗಟ್ಟುವುದು(?:\s+ಹೇಗೆ)?$|^ಹೇಗೆ\s+ತಡೆಗಟ್ಟುವುದು$|^बचाव(?:\s+कैसे)?$|^कैसे\s+बचें$|^बचाव\s+कैसे\s+करें$/,
  ],
  [
    "simple",
    /^(?:explain\s+)?(?:it\s+)?(?:in\s+)?(?:simple|simple\s+words|simple\s+language|easy\s+words|easy\s+language|briefly|short(?:ly)?)(?:\s+please)?$|^explain\s+simply(?:\s+please)?$|^explain\s+in\s+simple\s+words$|^simple\s+explanation$|^in\s+simple\s+words$|^simple$|^easy$|^simply$|^short\s+answer$|^ಸರಳವಾಗಿ(?:\s+ಹೇಳಿ)?$|^ಸರಳ\s+ಭಾಷೆಯಲ್ಲಿ(?:\s+ಹೇಳಿ)?$|^आसान\s+भाषा\s+में(?:\s+बताओ)?$|^आसानी\s+से\s+समझाओ$|^सरल\s+भाषा\s+में$/,
  ],
  [
    "steps",
    /^what\s+should\s+i\s+do(?:\s+now|\s+next)?$|^what\s+shall\s+i\s+do(?:\s+now)?$|^what\s+do\s+i\s+do(?:\s+now|\s+next)?$|^what\s+can\s+i\s+do(?:\s+now|\s+next)?$|^what\s+to\s+do(?:\s+now|\s+next)?$|^what\s+now$|^what\s+next$|^what\s+happens\s+next$|^next(?:\s+steps?)?$|^then\s+what$|^how$|^how\s+do\s+i\s+fix(?:\s+it)?$|^how\s+to\s+fix(?:\s+it)?$|^steps$|^give\s+me\s+(?:the\s+)?steps$|^tell\s+me\s+(?:what\s+to\s+do|the\s+steps)$|^what\s+should\s+we\s+do(?:\s+now|\s+next)?$|^enu\s+madbeku$|^enu\s+madali$|^munde\s+enu$|^ಮುಂದೇನು$|^ಈಗ\s+ಏನು\s+ಮಾಡಬೇಕು$|^ಏನು\s+ಮಾಡಬೇಕು$|^अब\s+क्या\s+(?:करूं|करूँ|करें)$|^आगे\s+क्या\s+(?:करूं|करूँ|करें)$|^क्या\s+(?:करूं|करूँ|करें)$/,
  ],
  [
    "why",
    /^why$|^why\s+is\s+(?:it|this|that)(?:\s+(?:risky|dangerous|a\s+scam|bad|flagged))?$|^why\s+(?:is|was)\s+(?:it|this|that)\s+(?:risky|dangerous|a\s+scam|bad|flagged)$|^why\s+does\s+(?:it|this|that)\s+happen$|^why\s+do\s+scammers\s+do\s+(?:it|this)$|^what\s+is\s+the\s+reason$|^how\s+does\s+(?:it|this|this\s+scam)\s+work$|^ಏಕೆ(?:\s+ಹೀಗೆ)?$|^क्यों(?:\s+ऐसा)?$/,
  ],
  [
    "more",
    /^(?:tell\s+me\s+)?more(?:\s+(?:about\s+it|details|information|info|please))?$|^tell\s+me\s+more$|^more\s+(?:details|information|info)$|^explain\s+more$|^continue(?:\s+please)?$|^go\s+on$|^anything\s+else$|^what\s+else(?:\s+should\s+i\s+know)?$|^ಇನ್ನಷ್ಟು(?:\s+ಹೇಳಿ)?$|^और\s+बताओ$|^और\s+जानकारी\s+दो$/,
  ],
  [
    "again",
    /^(?:say\s+)?(?:it\s+)?again$|^repeat(?:\s+(?:it|that))?$|^say\s+that\s+again$|^once\s+more$|^ಮತ್ತೆ(?:\s+ಹೇಳಿ)?$|^फिर\s+से(?:\s+बताओ)?$/,
  ],
  [
    "yes",
    /^(?:yes|yeah|yep|yup|ya|sure|haan|ha|houdu|aaytu|ಸರಿ|ಹೌದು|हाँ|हां|जी\s+हाँ)(?:\s+please)?$/,
  ],
  [
    "no",
    /^(?:no|nope|nah|not\s+now|no\s+thanks|no\s+thank\s+you|illa|beda|ಇಲ್ಲ|ಬೇಡ|नहीं|नही|जी\s+नहीं)$/,
  ],
  [
    "okay",
    /^(?:ok|okay|k|alright|all\s+right|got\s+it|i\s+see|fine|hmm+|achha|theek\s+hai|thik\s+hai|ಸರಿ|ठीक\s+है)(?:\s+(?:thanks|thank\s+you))?$/,
  ],
];

const LANGUAGE_TOPIC_WORDS_RE =
  /\b(?:work|works|working|model|models|sms|support|supports|understand|understands|validated|accuracy|detect|detects|handle|handles|trained|training|multilingual)\b/;
const LANGUAGE_PHRASE_KN_RE =
  /\b(?:in\s+|via\s+|through\s+)?(?:kannad(?:a|adalli|alli)|kannada\s+(?:me|mein|bhashe|madhyam))\b/;
const LANGUAGE_PHRASE_HI_RE =
  /\b(?:in\s+|via\s+|through\s+)?hindi(?:\s+(?:me|mein|bhasha|bhashe|madhyam))?\b/;
const LANGUAGE_PHRASE_EN_RE =
  /\b(?:in\s+|via\s+|through\s+)?english(?:\s+(?:me|mein|madhyam))?\b/;
const LANGUAGE_COMMAND_RE =
  /^(?:please\s+|kripya\s+|dayavittu\s+)?(?:explain|say|tell\s+me|answer|reply|talk|speak|write|continue|do\s+it|it|batao|bataiye|bata|bataao|samjhao|samjhaiye|samjhaye|helu|heli|kodu|hegidira|hegiddira)\b\s*/;
const LANGUAGE_FILLER_WORDS = new Set([
  "please", "kripya", "dayavittu", "swalpa", "a", "an", "the", "to", "me",
  "mein", "in", "via", "through", "bhashe", "madhyam", "bhasha",
]);
const WARNING_EXPLANATION_RE =
  /^(?:why (?:was|is) (?:this|my)(?: message| link)? flagged|(?:help me )?(?:understand|explain) this warning)[.?]?$/;

function cleanQuestion(value) {
  if (typeof value !== "string") return "";
  return value.replace(CONTROL_RE, " ").trim().slice(0, MAX_QUESTION_CHARS);
}

function stripGuidancePrefix(value) {
  return value.replace(GUIDANCE_PREFIX_RE, "").trim();
}

function extractUrlCandidate(value) {
  const text = cleanQuestion(value);
  if (!text) return "";
  const schemeMatch = text.match(/https?:\/\/[^\s<>"']+/i);
  if (schemeMatch) {
    const candidate = schemeMatch[0].replace(/[)\].,;!?]+$/, "");
    try {
      const parsed = new URL(candidate);
      if (parsed.protocol === "http:" || parsed.protocol === "https:") return candidate;
    } catch {
      return "";
    }
  }
  const bare = text.replace(/^[<("']+|[>)"'.,;!?]+$/g, "");
  if (!bare || /\s/.test(bare)) return "";
  const tld = "(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})";
  const label = "[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?";
  const bareUrl = new RegExp(
    `^(?:www\\.)?(?:${label}\\.)+${tld}(?::\\d{1,5})?(?:[/?#]\\S*)?$`,
    "i",
  );
  if (bareUrl.test(bare)) return bare;
  return "";
}

function normaliseMatch(value) {
  let text = cleanQuestion(value).toLowerCase().replace(/\u2019/g, "'");
  for (const [pattern, replacement] of CONTRACTIONS) {
    text = text.replace(pattern, replacement);
  }
  text = text.replace(PUNCT_RE, " ").replace(SPACE_RE, " ").trim();
  text = text.replace(ELONGATION_RE, "$1");
  return text;
}

function tokensOf(value) {
  const text = normaliseMatch(value);
  const raw = new Set(text.match(WORD_RE) || []);
  const tokens = new Set(raw);
  for (const token of raw) {
    if (token.length > 3 && token.endsWith("s") && !token.endsWith("ss")) {
      tokens.add(token.slice(0, -1));
    }
    if (token.length > 4 && token.endsWith("es")) {
      tokens.add(token.slice(0, -2));
    }
  }
  return tokens;
}

function detectScriptLanguage(value) {
  const text = cleanQuestion(value);
  if (KANNADA_RE.test(text)) return "kn";
  if (DEVANAGARI_RE.test(text)) return "hi";
  return "";
}

function detectLanguage(value) {
  const text = cleanQuestion(value);
  const script = detectScriptLanguage(text);
  if (script) return script;
  const tokens = new Set(text.toLowerCase().match(WORD_RE) || []);
  let hasKn = false;
  let hasHi = false;
  for (const token of tokens) {
    if (KANNADA_STRONG_TOKENS.has(token)) hasKn = true;
    if (HINDI_STRONG_TOKENS.has(token)) hasHi = true;
  }
  if (hasKn && !hasHi) return "kn";
  if (hasHi && !hasKn) return "hi";
  return "en";
}

function stripLanguageInstructions(plain, lang) {
  let value = plain;
  if (lang === "kn") {
    value = value.replace(new RegExp(LANGUAGE_PHRASE_KN_RE.source, "g"), " ");
  } else if (lang === "hi") {
    value = value.replace(new RegExp(LANGUAGE_PHRASE_HI_RE.source, "g"), " ");
  } else {
    value = value.replace(new RegExp(LANGUAGE_PHRASE_EN_RE.source, "g"), " ");
  }
  value = value.replace(SPACE_RE, " ").trim();
  for (let index = 0; index < 2; index += 1) {
    const updated = value.replace(LANGUAGE_COMMAND_RE, "").trim();
    if (updated === value) break;
    value = updated;
  }
  return value
    .split(" ")
    .filter((word) => word && !LANGUAGE_FILLER_WORDS.has(word))
    .join(" ")
    .trim();
}

function extractLanguageDirective(value) {
  const text = cleanQuestion(value);
  const script = detectScriptLanguage(text);
  const plain = normaliseMatch(text);
  if (script) {
    if (script === "kn" && KANNADA_SCRIPT_LANG_ONLY_RE.test(plain)) return ["kn", "", true];
    if (script === "hi" && HINDI_SCRIPT_LANG_ONLY_RE.test(plain)) return ["hi", "", true];
    return [script, text, true];
  }
  const hasKn = /\bkannad(?:a|adalli|alli)?\b/.test(plain);
  const hasHi = /\bhindi\b/.test(plain);
  const hasEn = /\benglish\b/.test(plain);
  if (!(hasKn || hasHi || hasEn)) return ["en", text, false];
  if (LANGUAGE_TOPIC_WORDS_RE.test(plain) && !LANGUAGE_COMMAND_RE.test(plain)) {
    return ["en", text, false];
  }
  const languageOnly =
    LANGUAGE_ONLY_RE.test(plain) ||
    /^(?:(?:please|kripya|dayavittu)\s+)?(?:in\s+)?english(?:\s+please)?$/.test(plain);
  if (
    !languageOnly &&
    !(
      LANGUAGE_PHRASE_KN_RE.test(plain) ||
      LANGUAGE_PHRASE_HI_RE.test(plain) ||
      LANGUAGE_PHRASE_EN_RE.test(plain) ||
      LANGUAGE_COMMAND_RE.test(plain)
    )
  ) {
    return ["en", text, false];
  }
  const lang = hasKn ? "kn" : hasHi ? "hi" : "en";
  return [lang, languageOnly ? "" : stripLanguageInstructions(plain, lang), true];
}

function stripLeadingGreeting(normalised) {
  const match = GREETING_PREFIX_RE.exec(normalised);
  return match ? match[1].trim() : "";
}

function detectInjection(value) {
  const lowered = cleanQuestion(value).toLowerCase();
  return INJECTION_PATTERNS.some((pattern) => lowered.includes(pattern));
}

function followUpVariant(value) {
  const plain = normaliseMatch(value);
  if (!plain) return "";
  for (const [name, pattern] of FOLLOW_UP_PATTERNS) {
    if (pattern.test(plain)) return name;
  }
  return "";
}

function channelOnly(value) {
  const plain = normaliseMatch(value);
  const match = CHANNEL_ONLY_RE.exec(plain);
  if (!match || !match.groups) return "";
  const token = match.groups.channel.replace(/\s+/g, "");
  if (token === "whatsapp") return "whatsapp";
  if (token === "sms" || token === "textmessage") return "sms";
  if (token === "email" || token === "e-mail" || token === "mail" || token === "gmail") return "email";
  return "";
}

function langCode(value) {
  return value === "kn" || value === "hi" ? value : "en";
}

function createAssistantState() {
  return {
    lastTopic: "",
    lastIntent: "",
    pendingTopic: "",
    channel: "",
    introduced: false,
    language: "en",
    turns: 0,
  };
}

function resetState(state) {
  Object.assign(state, createAssistantState());
  return state;
}

function snapshot(state) {
  const context = {
    last_topic: state.lastTopic || "",
    last_intent: state.lastIntent || "",
    pending_topic: state.pendingTopic || "",
    channel: ["whatsapp", "sms", "email"].includes(state.channel) ? state.channel : "",
    introduced: Boolean(state.introduced),
    language: langCode(state.language),
    turns: Math.min(Math.max(Number(state.turns) || 0, 0), 20),
  };
  return context;
}

function noteOf(...parts) {
  return parts.filter(Boolean).join(" ").trim();
}

function quickRepliesFor(entry, lang) {
  if (lang === "kn" || lang === "hi") return [...FOLLOW_UP_QR[lang]];
  return Array.isArray(entry.quickReplies) && entry.quickReplies.length
    ? [...entry.quickReplies]
    : [...FOLLOW_UP_QR.en];
}

function copySources(sources) {
  return (sources || []).map((source) => ({ ...source }));
}

function copyActions(actions) {
  return (actions || []).map((action) => ({ ...action }));
}

function finalize(reply, state) {
  return { ...reply, context: snapshot(state) };
}

function conversational(key, lang, state, options = {}) {
  if (options.increment !== false) state.turns += 1;
  state.language = lang;
  if (options.lastIntent !== undefined) state.lastIntent = options.lastIntent;
  return finalize(
    {
      answer: CONV[key] ? CONV[key][lang] || CONV[key].en || key : key,
      steps: [],
      sources: [],
      matchedTopic: "",
      matchQuality: key === "clarify" ? "clarify" : "conversational",
      note: options.note || "",
      injectionDetected: false,
      local: true,
      knowledgeVersion: KNOWLEDGE_VERSION,
      actions: [],
      quickReplies: [...(options.quickReplies || [])],
      language: lang,
    },
    state,
  );
}

function topicReply(entry, lang, state, options = {}) {
  const loc = lang === "kn" || lang === "hi" ? entry.locales && entry.locales[lang] : null;
  const notes = [LOCAL_NOTE];
  let summary;
  let steps;
  if (loc) {
    summary = loc.summary;
    steps = [...loc.steps];
    notes.push(LOCALE_NOTE[lang]);
  } else if (lang === "kn" || lang === "hi") {
    summary = entry.summary;
    steps = [...entry.steps];
    notes.push(ENGLISH_FALLBACK_NOTE[lang]);
  } else {
    summary = entry.summary;
    steps = [...entry.steps];
  }
  if (options.injection) notes.push(INJECTION_NOTE);
  state.lastTopic = entry.id;
  state.lastIntent = options.intent || "topic";
  state.language = lang;
  state.turns += 1;
  return finalize(
    {
      answer: summary,
      steps,
      sources: copySources(entry.sources),
      matchedTopic: entry.id,
      matchQuality: options.quality || "strong",
      note: noteOf(...notes),
      injectionDetected: Boolean(options.injection),
      local: true,
      knowledgeVersion: KNOWLEDGE_VERSION,
      actions: copyActions(entry.actions),
      quickReplies: quickRepliesFor(entry, lang),
      language: lang,
    },
    state,
  );
}

function followUpReply(entry, variant, lang, state, injection) {
  const loc = lang === "kn" || lang === "hi" ? entry.locales && entry.locales[lang] : null;
  const notes = [LOCAL_NOTE];
  if (lang === "kn" || lang === "hi") {
    notes.push(LOCALE_NOTE[lang]);
    if (!loc) notes.push(ENGLISH_FALLBACK_NOTE[lang]);
  }
  if (injection) notes.push(INJECTION_NOTE);

  let effective = variant;
  if (effective === "again") {
    effective =
      REPEATABLE_INTENTS.has(state.lastIntent) && state.lastIntent !== "again"
        ? state.lastIntent
        : "topic";
  }
  if (effective === "yes") effective = "steps";

  if (effective === "no" || effective === "okay") {
    state.lastTopic = entry.id;
    return conversational(effective, lang, state, {
      quickReplies: GENERAL_QR[lang],
      lastIntent: effective,
    });
  }

  const summary = loc ? loc.summary : entry.summary;
  const localizedSteps = loc ? [...loc.steps] : [...entry.steps];
  const simple =
    lang === "kn" || lang === "hi"
      ? (loc && loc.simple) || entry.simple || entry.summary
      : entry.simple || entry.summary;

  let answer = summary;
  let steps = [];
  if (effective === "example") {
    const example = entry.example || entry.summary;
    if (lang === "en") answer = example;
    else {
      answer = `${LEADS.example[lang]} ${example}`;
      notes.push(ENGLISH_PART_NOTE[lang]);
    }
  } else if (effective === "prevention") {
    answer = LEADS.prevention[lang];
    steps = lang === "en" ? [...(entry.prevention || entry.steps)] : localizedSteps;
  } else if (effective === "simple") {
    answer = simple || summary;
  } else if (effective === "why") {
    const why = entry.why || entry.summary;
    if (lang === "en") answer = why;
    else {
      answer = `${LEADS.why[lang]} ${why}`;
      notes.push(ENGLISH_PART_NOTE[lang]);
    }
  } else if (effective === "more") {
    if (lang === "en") {
      answer = entry.why || entry.summary;
      steps = [...(entry.prevention || entry.steps)];
    } else {
      answer = summary;
      steps = localizedSteps;
    }
  } else if (effective === "steps") {
    answer = LEADS.steps[lang];
    steps = localizedSteps;
  } else {
    answer = summary;
    steps = localizedSteps;
    effective = "topic";
  }

  state.lastTopic = entry.id;
  state.lastIntent = effective;
  state.language = lang;
  state.turns += 1;
  return finalize(
    {
      answer,
      steps,
      sources: copySources(entry.sources),
      matchedTopic: entry.id,
      matchQuality: "strong",
      note: noteOf(...notes),
      injectionDetected: Boolean(injection),
      local: true,
      knowledgeVersion: KNOWLEDGE_VERSION,
      actions: copyActions(entry.actions),
      quickReplies: quickRepliesFor(entry, lang),
      language: lang,
    },
    state,
  );
}

function fallbackReply(targetLang, state, injection) {
  const lang = langCode(targetLang);
  const notes = [
    LOCAL_NOTE,
    "This is curated general guidance, not a judgement about a specific message.",
  ];
  if (injection) notes.push(INJECTION_NOTE);
  if (lang === "kn" || lang === "hi") notes.push(LOCALE_NOTE[lang]);
  state.lastTopic = "";
  state.lastIntent = "fallback";
  state.pendingTopic = "";
  state.language = lang;
  state.turns += 1;
  return finalize(
    {
      answer: FALLBACK_TEXT[lang],
      steps: [...FALLBACK_STEPS[lang]],
      sources: [],
      matchedTopic: "",
      matchQuality: "fallback",
      note: noteOf(...notes),
      injectionDetected: Boolean(injection),
      local: true,
      knowledgeVersion: KNOWLEDGE_VERSION,
      actions: [],
      quickReplies: [...FALLBACK_QR[lang]],
      language: lang,
    },
    state,
  );
}

function scoreEntry(entry, tokens, state) {
  let score = 0;
  for (const keyword of entry.keywords) {
    const keywordPlain = normaliseMatch(keyword);
    if (!keywordPlain) continue;
    const parts = keywordPlain.split(" ");
    if (parts.length === 1) {
      if (tokens.has(parts[0])) score += 3;
    } else if (parts.every((part) => tokens.has(part))) {
      score += 4;
    }
  }
  if (tokens.has(entry.id)) score += 4;
  if (state.lastTopic === entry.id) {
    for (const token of tokens) {
      if (CONTEXT_TOKENS.has(token)) {
        score += 6;
        break;
      }
    }
  }
  return score;
}

function warningExplanationReply(injection, state) {
  return finalize(
    {
      answer:
        "A warning means a local rule matched, not that fraud is proven. I cannot see your page or messages.",
      steps: [
        "Open Why was this flagged? or review the scan reasons.",
        "Check the real domain and look for requests for codes or money.",
        "Use the official app or a number you know. Never share an OTP or PIN.",
      ],
      sources: copySources(OFFICIAL_LINKS),
      matchedTopic: "warning_signs",
      matchQuality: "topic",
      note: LOCAL_NOTE,
      injectionDetected: Boolean(injection),
      local: true,
      knowledgeVersion: KNOWLEDGE_VERSION,
      actions: [],
      quickReplies: ["What should I do?", "How do I report fraud?", "How does the scan work?"],
      language: "en",
    },
    state,
  );
}

function askLocalConversation(question, state) {
  const memory = state || createAssistantState();
  const cleaned = cleanQuestion(question);
  const rawPlain = normaliseMatch(cleaned);
  const injection = detectInjection(cleaned);

  if (rawPlain && RESET_RE.test(rawPlain)) {
    const lang = langCode(detectLanguage(cleaned));
    resetState(memory);
    memory.language = lang;
    return finalize(
      {
        answer: CONV.reset[lang],
        steps: [],
        sources: [],
        matchedTopic: "",
        matchQuality: "conversational",
        note: lang === "en" ? "Conversation memory cleared." : "",
        injectionDetected: false,
        local: true,
        knowledgeVersion: KNOWLEDGE_VERSION,
        actions: [],
        quickReplies: [...GENERAL_QR[lang]],
        language: lang,
      },
      memory,
    );
  }

  if (!cleaned) {
    const lang = langCode(memory.language);
    return finalize(
      {
        answer: CONV.empty[lang],
        steps: [],
        sources: [],
        matchedTopic: "",
        matchQuality: "fallback",
        note: LOCAL_NOTE,
        injectionDetected: false,
        local: true,
        knowledgeVersion: KNOWLEDGE_VERSION,
        actions: [],
        quickReplies: [...GENERAL_QR[lang]],
        language: lang,
      },
      memory,
    );
  }

  const [directiveLang, remainder, explicit] = extractLanguageDirective(cleaned);
  let target = explicit ? remainder : cleaned;
  let plainTarget = normaliseMatch(target);
  const detected = detectLanguage(cleaned);
  const explicitLang = explicit ? directiveLang : "";
  let topicLang;
  if (explicitLang === "kn" || explicitLang === "hi" || explicitLang === "en") {
    topicLang = explicitLang;
  } else if (detected === "kn" || detected === "hi") {
    topicLang = detected;
  } else if (
    (memory.language === "kn" || memory.language === "hi") &&
    plainTarget &&
    plainTarget.split(" ").length <= 4
  ) {
    topicLang = memory.language;
  } else {
    topicLang = "en";
  }
  let convLang;
  if (explicitLang === "kn" || explicitLang === "hi" || explicitLang === "en") {
    convLang = explicitLang;
  } else if (detected === "kn" || detected === "hi") {
    convLang = detected;
  } else {
    convLang = "en";
  }

  if (!plainTarget) {
    if (explicit) {
      const lang = langCode(topicLang);
      memory.language = lang;
      if (
        BY_ID[memory.lastTopic] &&
        !NON_TOPIC_INTENTS.has(memory.lastIntent)
      ) {
        return topicReply(BY_ID[memory.lastTopic], lang, memory, {
          injection,
          intent: "topic",
        });
      }
      memory.lastIntent = "language";
      memory.turns += 1;
      return finalize(
        {
          answer: CONV.language_help[lang],
          steps: [],
          sources: [],
          matchedTopic: "",
          matchQuality: "conversational",
          note: LOCALE_NOTE[lang] || "",
          injectionDetected: injection,
          local: true,
          knowledgeVersion: KNOWLEDGE_VERSION,
          actions: [],
          quickReplies: [...GENERAL_QR[lang]],
          language: lang,
        },
        memory,
      );
    }
    return fallbackReply(topicLang, memory, injection);
  }

  const greetingTail = stripLeadingGreeting(plainTarget);
  if (greetingTail) {
    plainTarget = greetingTail;
    target = greetingTail;
  }

  if (GREETING_RE.test(plainTarget)) {
    memory.language = convLang;
    let key;
    if (["morning", "ಶುಭೋದಯ", "ಸುಪ್ರಭಾತ", "प्रभात"].some((word) => plainTarget.includes(word))) {
      key = "morning";
    } else if (["afternoon", "ಮಧ್ಯಾಹ್ನ"].some((word) => plainTarget.includes(word))) {
      key = "afternoon";
    } else if (["evening", "ಸಂಜೆ", "संध्या"].some((word) => plainTarget.includes(word))) {
      key = "evening";
    } else {
      key = memory.introduced ? "greeting_again" : "greeting";
    }
    memory.introduced = true;
    return conversational(key, convLang, memory, { lastIntent: "greeting" });
  }

  if (HOW_ARE_YOU_RE.test(plainTarget)) {
    memory.language = convLang;
    return conversational("how_are_you", convLang, memory, { lastIntent: "how_are_you" });
  }
  if (ARE_YOU_THERE_RE.test(plainTarget)) {
    memory.language = convLang;
    return conversational("are_you_there", convLang, memory, { lastIntent: "are_you_there" });
  }
  if (WHO_ARE_YOU_RE.test(plainTarget)) {
    memory.language = convLang;
    const key = memory.introduced ? "who_are_you_again" : "who_are_you";
    memory.introduced = true;
    return conversational(key, convLang, memory, {
      quickReplies: GENERAL_QR[convLang].slice(0, 2),
      lastIntent: "who_are_you",
    });
  }
  if (USAGE_RE.test(plainTarget) || USAGE_RE.test(stripGuidancePrefix(plainTarget))) {
    memory.language = convLang;
    return conversational("usage", convLang, memory, {
      quickReplies: [...(USAGE_QR[convLang] || USAGE_QR.en)],
      lastIntent: "usage",
    });
  }
  if (CAPABILITIES_RE.test(plainTarget) || CAPABILITIES_RE.test(stripGuidancePrefix(plainTarget))) {
    memory.language = convLang;
    return conversational("capabilities", convLang, memory, {
      quickReplies: GENERAL_QR[convLang],
      lastIntent: "capabilities",
    });
  }
  if (THANKS_RE.test(plainTarget)) {
    memory.language = convLang;
    return conversational("thanks", convLang, memory, { lastIntent: "thanks" });
  }
  if (BYE_RE.test(plainTarget)) {
    memory.language = convLang;
    return conversational("bye", convLang, memory, { lastIntent: "bye" });
  }

  if (!injection && WARNING_EXPLANATION_RE.test(plainTarget)) {
    return warningExplanationReply(injection, memory);
  }

  if (AMBIGUOUS_RE.test(plainTarget)) {
    memory.language = convLang;
    memory.lastTopic = "";
    memory.pendingTopic = "";
    return conversational("clarify", convLang, memory, {
      quickReplies: [
        "Someone asked for my OTP",
        "I got a suspicious message",
        "Money left my account",
      ],
      lastIntent: "clarify",
    });
  }

  const variant = followUpVariant(plainTarget);
  if (variant) {
    const lang = langCode(topicLang);
    memory.language = lang;
    if (BY_ID[memory.lastTopic]) {
      return followUpReply(BY_ID[memory.lastTopic], variant, lang, memory, injection);
    }
    if (variant === "no" || variant === "okay") {
      memory.lastTopic = "";
      return conversational(variant, lang, memory, {
        quickReplies: GENERAL_QR[lang],
        lastIntent: variant,
      });
    }
    memory.lastTopic = "";
    memory.pendingTopic = "";
    return conversational("clarify", lang, memory, {
      quickReplies: GENERAL_QR[lang],
      lastIntent: "clarify",
    });
  }

  const channel = channelOnly(target);
  if (channel) {
    const entry = BY_ID[CHANNEL_ENTRY[channel]];
    memory.channel = channel;
    memory.language = langCode(topicLang);
    return topicReply(entry, langCode(topicLang), memory, {
      injection,
      intent: "channel",
      quality: "strong",
    });
  }

  const tokens = tokensOf(target);
  if (tokens.has("whatsapp")) memory.channel = "whatsapp";
  else if (tokens.has("sms")) memory.channel = "sms";
  else if (tokens.has("email") || tokens.has("gmail") || tokens.has("mail")) {
    memory.channel = "email";
  }

  let bestEntry = null;
  let bestScore = 0;
  for (const entry of ENTRIES) {
    const score = scoreEntry(entry, tokens, memory);
    if (score > bestScore) {
      bestScore = score;
      bestEntry = entry;
    }
  }

  if (bestEntry && bestScore > 0) {
    const lang = langCode(topicLang);
    const quality = bestScore >= 6 ? "strong" : "related";
    memory.language = lang;
    return topicReply(bestEntry, lang, memory, {
      injection,
      intent: "topic",
      quality,
    });
  }

  return fallbackReply(topicLang, memory, injection);
}

function findLocalAnswer(question) {
  return askLocalConversation(question, createAssistantState());
}

function createConversation() {
  let state = createAssistantState();
  return {
    ask(question) {
      return askLocalConversation(question, state);
    },
    reset() {
      state = resetState(state);
      return snapshot(state);
    },
    context() {
      return snapshot(state);
    },
  };
}

function buildAssistantPayload(question) {
  const clean = cleanQuestion(question);
  return {
    payload: { question: clean },
    characters: clean.length,
    truncated: typeof question === "string" && cleanQuestion(question).length < question.trim().length,
  };
}

function isSafeHref(value) {
  if (typeof value !== "string") return "";
  const href = value.trim();
  if (!href || href.length > 500 || /[\s<>"'\\]/.test(href)) return "";
  if (href.startsWith("/") && !href.startsWith("//")) return href;
  if (href.startsWith("https://")) {
    try {
      if (new URL(href).protocol === "https:") return href;
    } catch {
      return "";
    }
  }
  if (/^tel:\+?[0-9-]{3,20}$/.test(href)) return href;
  return "";
}

function resolveActionHref(action) {
  if (!action || typeof action !== "object") return "";
  const href = isSafeHref(action.href);
  if (!href) return "";
  if (href.startsWith("/") && !href.startsWith("//")) return `${SITE_BASE}${href}`;
  return href;
}

function sanitizeText(value, maxChars = 4000) {
  if (typeof value !== "string") return "";
  let text = value.replace(/\r\n?/g, "\n").replace(CONTROL_RE, " ");
  text = text.replace(/```[A-Za-z0-9_-]*\s*|\s*```/g, "");
  text = text.replace(
    /\[([^\]]+)\]\((https:\/\/[^)\s]+)\)/g,
    (_, label, url) => `${label} (${url})`,
  );
  text = text.replace(/`([^`]*)`/g, "$1");
  text = text.replace(/(\*\*|__)(.+?)\1/g, "$2");
  text = text.replace(/(?<![\w*])\*(?!\s)([^*\n]+?)\*(?![\w*])/g, "$1");
  text = text.replace(/^[ \t]{0,3}#{1,6}[ \t]*/gm, "");
  text = text.replace(/^[ \t]*[-*+\u2022][ \t]+/gm, "\u2022 ");
  text = text.replace(/[ \t]+/g, " ");
  text = text
    .split("\n")
    .map((line) => line.trim())
    .join("\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
  if (text.length > maxChars) return `${text.slice(0, maxChars - 1).trimEnd()}\u2026`;
  return text;
}

function sanitizeSources(value) {
  if (!Array.isArray(value)) return [];
  const sources = [];
  const seen = new Set();
  for (const item of value) {
    if (!item || typeof item !== "object") continue;
    const url = isSafeHref(item.url);
    if (!url || url.startsWith("/")) continue;
    const rawName = typeof item.name === "string" ? item.name.replace(SPACE_RE, " ").trim() : "";
    const name = (rawName || (url.startsWith("tel:") ? `Call ${url.slice(4)}` : url)).slice(0, 160);
    const key = `${name}|${url}`;
    if (seen.has(key)) continue;
    seen.add(key);
    const source = { name, url };
    if (typeof item.note === "string" && item.note.trim()) {
      source.note = item.note.replace(SPACE_RE, " ").trim().slice(0, 240);
    }
    sources.push(source);
    if (sources.length >= 5) break;
  }
  return sources;
}

function sanitizeActions(value) {
  if (!Array.isArray(value)) return [];
  const actions = [];
  const seen = new Set();
  for (const item of value) {
    if (!item || typeof item !== "object") continue;
    const href = isSafeHref(item.href);
    const label =
      typeof item.label === "string" ? item.label.replace(SPACE_RE, " ").trim().slice(0, 80) : "";
    if (!label || !href) continue;
    const key = `${label}|${href}`;
    if (seen.has(key)) continue;
    seen.add(key);
    const kind = href.startsWith("/")
      ? "internal"
      : href.startsWith("https://")
        ? "external"
        : "tel";
    actions.push({ label, href, kind });
    if (actions.length >= 5) break;
  }
  return actions;
}

function sanitizeQuickReplies(value) {
  if (!Array.isArray(value)) return [];
  const replies = [];
  for (const item of value) {
    if (typeof item !== "string") continue;
    const text = item.replace(SPACE_RE, " ").trim().slice(0, 120);
    if (!text || replies.includes(text)) continue;
    replies.push(text);
    if (replies.length >= 5) break;
  }
  return replies;
}

function formatHostedAssistantResponse(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) {
    return {
      answer: "The service returned an unexpected response. Treat it as unverified.",
      steps: [],
      sources: [],
      matchedTopic: "",
      matchQuality: "error",
      note: "Hosted response could not be read.",
      local: false,
      externalAiUsed: false,
      actions: [],
      quickReplies: [],
      language: "en",
    };
  }
  const steps = Array.isArray(raw.steps)
    ? raw.steps
        .map((item) => sanitizeText(item, 1200))
        .filter((item) => Boolean(item))
        .slice(0, 6)
    : [];
  const answer = sanitizeText(raw.answer, 3000) || "No answer text was returned.";
  const language = raw.language === "kn" || raw.language === "hi" ? raw.language : "en";
  return {
    answer,
    steps,
    sources: sanitizeSources(raw.sources),
    matchedTopic: typeof raw.matched_topic === "string" ? raw.matched_topic.slice(0, 80) : "",
    matchQuality: typeof raw.match_quality === "string" ? raw.match_quality.slice(0, 40) : "",
    note:
      sanitizeText(raw.note, 800) ||
      "Hosted answer received. It uses the same curated knowledge base.",
    injectionDetected: raw.injection_detected === true,
    local: false,
    knowledgeVersion:
      typeof raw.knowledge_version === "string" ? raw.knowledge_version.slice(0, 40) : "",
    externalAiUsed: raw.external_ai_used === true,
    externalAiConfigured: raw.external_ai_configured === true,
    actions: sanitizeActions(raw.actions),
    quickReplies: sanitizeQuickReplies(raw.quick_replies),
    language,
  };
}

export {
  KNOWLEDGE_VERSION,
  MAX_QUESTION_CHARS,
  OFFICIAL_LINKS,
  SITE_BASE,
  QUICK_PROMPTS,
  ENTRIES,
  cleanQuestion,
  extractUrlCandidate,
  findLocalAnswer,
  askLocalConversation,
  createAssistantState,
  createConversation,
  buildAssistantPayload,
  formatHostedAssistantResponse,
  resolveActionHref,
  sanitizeText,
};
