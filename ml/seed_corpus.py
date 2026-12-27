"""Curated Indian & global seed examples and synthetic training variations."""

SEED_NOTIFICATIONS = [
    # E-Commerce & Deliveries (Essential = 0)
    {"pkg": "com.meesho.supply", "channel": "orders", "title": "Order Dispatched!", "text": "Your Meesho order #8491823 has been dispatched and is on its way with Shadowfax.", "label": 0},
    {"pkg": "com.meesho.supply", "channel": "orders", "title": "Out for Delivery", "text": "Your package containing Printed Cotton Kurta is out for delivery today.", "label": 0},
    {"pkg": "com.meesho.supply", "channel": "orders", "title": "Delivered Successfully", "text": "Your order #7123910 was delivered. Tap to rate your experience.", "label": 0},
    {"pkg": "com.meesho.supply", "channel": "orders", "title": "Refund Processed", "text": "Refund of Rs 499 for returned item has been credited to your bank account.", "label": 0},
    {"pkg": "com.flipkart.android", "channel": "order_updates", "title": "Item Shipped", "text": "Your Sony WH-1000XM5 headphones have been shipped via Ekart Logistics.", "label": 0},
    {"pkg": "com.flipkart.android", "channel": "order_updates", "title": "Out for delivery today", "text": "Delivery executive Ramesh (9876543210) will deliver your order by 7 PM.", "label": 0},
    {"pkg": "in.amazon.mShop.android.shopping", "channel": "shipment_updates", "title": "Arriving today by 9 PM", "text": "Your Amazon package with Organic Green Tea is arriving today.", "label": 0},
    {"pkg": "in.amazon.mShop.android.shopping", "channel": "shipment_updates", "title": "Package Delivered", "text": "Your parcel was handed to resident at front door.", "label": 0},
    {"pkg": "com.myntra.android", "channel": "orders", "title": "Order Confirmed!", "text": "We have received your order for Levi's 511 Slim Jeans. Estimated delivery: Thursday.", "label": 0},
    {"pkg": "com.myntra.android", "channel": "orders", "title": "Delivery OTP", "text": "Share OTP 4829 with the delivery agent to receive your Myntra order.", "label": 0},

    # E-Commerce & Deliveries (Promotional = 1)
    {"pkg": "com.meesho.supply", "channel": "promotions", "title": "Mega Blockbuster Sale is LIVE!", "text": "Grab kurtis, sarees and shirts starting at just Rs 99! Shop before stock ends.", "label": 1},
    {"pkg": "com.meesho.supply", "channel": "default", "title": "Price dropped on items in your wishlist!", "text": "The Floral Dress you liked is now 40% OFF. Order now before price goes up.", "label": 1},
    {"pkg": "com.meesho.supply", "channel": "general", "title": "Flat Rs 100 Cashback Waiting", "text": "Complete your pending purchase today and claim instant cashback in wallet.", "label": 1},
    {"pkg": "com.flipkart.android", "channel": "offers", "title": "Big Billion Days are BACK!", "text": "Up to 80% off on Smart TVs, Laptops, and Air Conditioners. Early access tonight.", "label": 1},
    {"pkg": "com.flipkart.android", "channel": "recommendations", "title": "Still looking for Shoes?", "text": "Top trending Puma and Nike sneakers selected just for you with flat 50% discount.", "label": 1},
    {"pkg": "in.amazon.mShop.android.shopping", "channel": "deals", "title": "Lightning Deal of the Day!", "text": "Save up to 60% on Home & Kitchen appliances. Ends in 2 hours.", "label": 1},
    {"pkg": "com.myntra.android", "channel": "promo", "title": "VIP Pass Unlocked for You!", "text": "Use coupon code FASHION50 to get extra 50% off on premium brands.", "label": 1},
    {"pkg": "com.lenskart.app", "channel": "offers", "title": "Buy 1 Get 1 FREE on Eyeglasses", "text": "Gold membership special offer. Use code FREEFRAME at checkout.", "label": 1},
    {"pkg": "com.snitch.app", "channel": "marketing", "title": "New Drop: Oversized Tees are here", "text": "Upgrade your streetwear wardrobe. Limited pieces available.", "label": 1},

    # Food & Quick Commerce: Orders (Essential = 0)
    {"pkg": "in.swiggy.android", "channel": "live_tracking", "title": "Order Placed", "text": "Meghana Foods has accepted your order and started preparing your Biryani.", "label": 0},
    {"pkg": "in.swiggy.android", "channel": "live_tracking", "title": "Delivery Partner Assigned", "text": "Sunil is on the way to pick up your order from Meghana Foods.", "label": 0},
    {"pkg": "in.swiggy.android", "channel": "live_tracking", "title": "Order Arriving!", "text": "Your delivery partner Sunil is 2 minutes away from your location.", "label": 0},
    {"pkg": "com.application.zomato", "channel": "order_status", "title": "Food is being prepared", "text": "Chef at Truffles is grilling your burger. ETA 25 mins.", "label": 0},
    {"pkg": "com.application.zomato", "channel": "order_status", "title": "Order delivered at your door", "text": "Enjoy your meal! Please rate your delivery partner.", "label": 0},
    {"pkg": "com.grofers.customerapp", "channel": "order_delivery", "title": "Blinkit Order Packed", "text": "Your 6 items have been packed and handed over to partner at dark store.", "label": 0},
    {"pkg": "com.grofers.customerapp", "channel": "order_delivery", "title": "Delivered in 9 minutes", "text": "Your groceries order #BK8291 has been delivered to door.", "label": 0},
    {"pkg": "com.bigbasket.mobileapp", "channel": "bb_orders", "title": "Order Dispatched", "text": "Your BigBasket daily order will arrive between 6:00 AM - 7:00 AM.", "label": 0},

    # Food & Quick Commerce: Promotional (Promo = 1)
    {"pkg": "in.swiggy.android", "channel": "offers_recommendations", "title": "Midday Cravings?", "text": "Craving cheese burst pizza? Get 50% off up to Rs 120 with code SWIGGYIT.", "label": 1},
    {"pkg": "in.swiggy.android", "channel": "marketing", "title": "Free Dessert on Us!", "text": "Order dessert worth Rs 199 from top bakeries around you.", "label": 1},
    {"pkg": "com.application.zomato", "channel": "marketing_push", "title": "Chai and Pakoda weather outside! ☕", "text": "Order hot snacks now and enjoy 40% discount with Zomato Gold.", "label": 1},
    {"pkg": "com.application.zomato", "channel": "promotions", "title": "Did someone say Biryani?", "text": "Flat Rs 150 OFF on top rated biryani restaurants near HSR Layout.", "label": 1},
    {"pkg": "com.grofers.customerapp", "channel": "deals", "title": "Weekend Mega Grocery Savings", "text": "Atta, Dal, Oil at lowest prices of the month. Stock up your pantry.", "label": 1},
    {"pkg": "com.bigbasket.mobileapp", "channel": "promo_push", "title": "Fresh Alphonso Mangoes at 30% Off", "text": "Sweetest harvest of the season delivered right to your kitchen.", "label": 1},

    # Cabs & Rides (Essential = 0 vs Promo = 1)
    {"pkg": "com.ubercab", "channel": "ride_status", "title": "Driver Arriving in 3 mins", "text": "Rakesh in a White Swift Dzire (KA01AB1234) is on the way.", "label": 0},
    {"pkg": "com.ubercab", "channel": "ride_status", "title": "Your Uber PIN is 8492", "text": "Share this PIN with your driver to start your trip.", "label": 0},
    {"pkg": "com.rapido.passenger", "channel": "ride_tracking", "title": "Captain Assigned", "text": "Captain Suresh will reach your pickup spot in 2 minutes. Helmet provided.", "label": 0},
    {"pkg": "com.rapido.passenger", "channel": "ride_tracking", "title": "Ride Completed", "text": "Rs 85 paid via UPI. Thanks for riding with Rapido.", "label": 0},
    {"pkg": "com.ubercab", "channel": "marketing", "title": "Plan your weekend getaway", "text": "Book an Uber Intercity and get 20% off on your round trip to Mysore.", "label": 1},
    {"pkg": "com.rapido.passenger", "channel": "offers", "title": "Beat the Monday traffic blues", "text": "Save Rs 30 on your next 3 bike taxi rides with code RAPIDO30.", "label": 1},

    # Banking, Payments & OTPs (Essential = 0 vs Promo = 1)
    {"pkg": "com.phonepe.app", "channel": "transactions", "title": "Payment Successful", "text": "Rs 450 paid to Swiggy. Debited from HDFC Bank A/c **4829.", "label": 0},
    {"pkg": "com.phonepe.app", "channel": "transactions", "title": "Money Received!", "text": "You received Rs 2,500 from Rohit Sharma via PhonePe UPI.", "label": 0},
    {"pkg": "com.google.android.apps.nbu.paisa.user", "channel": "payment_alerts", "title": "Paid Rs 120", "text": "Paid to Sharma Tea Stall via Google Pay UPI.", "label": 0},
    {"pkg": "com.zaggle.zaggleapp", "channel": "card_alerts", "title": "Card Debited", "text": "Your Zaggle Meal Card was debited for Rs 320 at Subway.", "label": 0},
    {"pkg": "android", "channel": "otp", "title": "HDFC Bank NetBanking OTP", "text": "839201 is your secret OTP for transaction at Amazon. Never share OTP with anyone.", "label": 0},
    {"pkg": "android", "channel": "otp", "title": "SBI Card Authentication", "text": "OTP is 591284 for online purchase of Rs 1,499 on Flipkart.", "label": 0},
    {"pkg": "com.phonepe.app", "channel": "PROMOTIONAL_CHANNEL_ID", "title": "Pre-Approved Loan of Rs 5 Lakhs!", "text": "Instant money in your bank account with zero paperwork. Check eligibility in 60s.", "label": 1},
    {"pkg": "com.phonepe.app", "channel": "PROMOTIONAL_CHANNEL_ID", "title": "Gold Rush on PhonePe", "text": "Buy 24K pure digital gold starting at just Rs 100 and win assured cashback.", "label": 1},
    {"pkg": "com.zaggle.zaggleapp", "channel": "fcm_fallback_notification_channel", "title": "Exclusive Dining Deals for Zaggle Cardholders", "text": "Get flat 25% discount at partner restaurants across Bangalore.", "label": 1},

    # Investments & Mutual Funds (Essential = 0 vs Promo = 1)
    {"pkg": "com.gooogle.android.kuvera.app", "channel": "app_transactional", "title": "SIP Successfully Executed", "text": "Monthly SIP of Rs 5,000 for Parag Parikh Flexi Cap Fund has been processed.", "label": 0},
    {"pkg": "com.gooogle.android.kuvera.app", "channel": "app_transactional", "title": "Order Placed with AMC", "text": "Your lump sum investment order #KV8921 has been placed with Nippon India.", "label": 0},
    {"pkg": "com.gooogle.android.kuvera.app", "channel": "download_channel", "title": "Capital Gains Statement Ready", "text": "Your tax statement for FY 2025-26 has finished downloading.", "label": 0},
    {"pkg": "com.gooogle.android.kuvera.app", "channel": "app_transactional", "title": "Are you paying too much in expense ratio?", "text": "Switch your regular mutual funds to direct plans in 1 tap and save up to 1.5% extra.", "label": 1},
    {"pkg": "com.gooogle.android.kuvera.app", "channel": "high_importance_channel", "title": "Markets are at All-Time Highs", "text": "Find out where smart investors are reallocating their portfolio this week.", "label": 1},

    # Health & Vitals (Essential = 0 vs Promo = 1)
    {"pkg": "com.sec.android.app.shealth", "channel": "channel.062.medications", "title": "Medication Reminder", "text": "Time to take Vitamin D3 (1 tablet) after lunch.", "label": 0},
    {"pkg": "com.sec.android.app.shealth", "channel": "channel.061.heartrate", "title": "High Heart Rate Alert", "text": "Your resting heart rate exceeded 110 bpm while inactive for 10 minutes.", "label": 0},
    {"pkg": "com.sec.android.app.shealth", "channel": "channel.03.sport", "title": "Workout Completed: Outdoor Running", "text": "Distance: 5.2 km | Time: 28 mins | Avg Pace: 5'23\"/km. Great job!", "label": 0},
    {"pkg": "com.sec.android.app.shealth", "channel": "channel.100.challenges", "title": "Join the Global October Step Challenge", "text": "Compete with 50,000 participants worldwide and win virtual badges.", "label": 1},

    # Workplace & Social Messaging (Essential = 0 vs Promo = 1)
    {"pkg": "com.linkedin.android", "channel": "InvitationAndMessagingChannelWithSound", "title": "Ananya Sharma sent you a message", "text": "Hi Alex, I came across your profile and wanted to connect regarding an Engineering role.", "label": 0},
    {"pkg": "com.linkedin.android", "channel": "JobsAndOpportunitiesChannelWithSound", "title": "Software Engineer role matches your profile", "text": "Google is hiring for Senior Software Engineer in Bengaluru.", "label": 0},
    {"pkg": "com.linkedin.android", "channel": "SignInAndSecurityChannelWithSound", "title": "New login alert", "text": "A new sign-in was detected from Chrome on macOS in Bangalore.", "label": 0},
    {"pkg": "com.linkedin.android", "channel": "NewsAndArticlesChannelWithSound", "title": "Today's Top Professional Stories", "text": "Tech hiring market shows positive signs as startups raise new funding rounds.", "label": 1},
    {"pkg": "com.linkedin.android", "channel": "DefaultChannelWithSound", "title": "People are viewing your profile", "text": "5 people viewed your profile this week. Upgrade to Premium to see who they are.", "label": 1},
    {"pkg": "com.techmash.playo", "channel": "match_chat", "title": "Badminton Group Chat", "text": "Aman: Is the court booked for 7 AM tomorrow?", "label": 0},
    {"pkg": "com.techmash.playo", "channel": "clevertapchannel", "title": "Sunday was meant for resting? 🏸", "text": "Sari, one game won't count. Right? Book a slot at Playo arena near you.", "label": 1},
    {"pkg": "com.duolingo", "channel": "daily_reminder", "title": "Keep your 45-day streak alive!", "text": "Just 3 minutes of Spanish practice to protect your streak today.", "label": 0},
    {"pkg": "com.duolingo", "channel": "marketing", "title": "Super Duolingo: 60% Off Family Plan", "text": "Unlimited hearts, practice hub, and no ads. Limited time promotion.", "label": 1},
]


def build_synthetic_samples() -> list[dict]:
    """Generates templated training variations (kept strictly out of validation)."""
    samples: list[dict] = []
    order_items = ["Sneakers", "T-shirt", "Smartphone", "Air Fryer", "Headphones", "Protein Powder", "Desk Mat", "Keyboard"]
    couriers = ["Delhivery", "BlueDart", "Shadowfax", "Ekart", "Amazon Logistics", "DTDC"]
    discounts = ["40%", "50%", "60%", "70%", "80%", "Flat Rs 200", "Flat Rs 500"]
    categories = ["Fashion", "Electronics", "Groceries", "Footwear", "Home Decor", "Beauty & Care"]
    banks = ["HDFC Bank", "ICICI Bank", "SBI", "Axis Bank", "Kotak Bank"]

    for item_id, item in enumerate(order_items):
        for courier_id, courier in enumerate(couriers):
            samples.append({
                "pkg": "com.flipkart.android",
                "channel": "orders",
                "title": f"Order Dispatched: {item}",
                "text": f"Your order containing {item} is in transit with {courier}. Tracking ID: FKT{100000 + item_id * len(couriers) + courier_id}.",
                "label": 0,
                "is_synthetic": True,
            })
            samples.append({
                "pkg": "in.amazon.mShop.android.shopping",
                "channel": "shipping",
                "title": f"Delivering today: {item}",
                "text": f"Your package with {item} will be delivered today by 8 PM by {courier}.",
                "label": 0,
                "is_synthetic": True,
            })

    for cat in categories:
        for disc in discounts:
            samples.append({
                "pkg": "com.meesho.supply",
                "channel": "marketing",
                "title": f"{disc} OFF on all {cat}!",
                "text": f"Massive festive discounts on top {cat}. Claim free shipping on orders above Rs 199.",
                "label": 1,
                "is_synthetic": True,
            })
            samples.append({
                "pkg": "com.flipkart.android",
                "channel": "offers",
                "title": f"Flash Sale Alert: {cat} at {disc} Off",
                "text": "Hurry! Exclusive deal valid for the next 3 hours only. Add to cart now.",
                "label": 1,
                "is_synthetic": True,
            })

    for bank_id, bank in enumerate(banks):
        samples.append({
            "pkg": "android",
            "channel": "otp",
            "title": f"{bank} Online Transaction OTP",
            "text": f"Your one-time password is {100000 + bank_id} for online payment. Valid for 5 minutes. Do not share.",
            "label": 0,
            "is_synthetic": True,
        })
        samples.append({
            "pkg": "com.phonepe.app",
            "channel": "PROMOTIONAL_CHANNEL_ID",
            "title": f"Special Offer from {bank} on PhonePe",
            "text": f"Get a pre-approved credit card from {bank} with lifetime zero annual fees. Apply now.",
            "label": 1,
            "is_synthetic": True,
        })

    return samples
