"""Generate clear neural English narration segments for SaigonBite_Demo.mp4 via edge-tts."""
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

HERE = Path(__file__).resolve().parent
SEG_DIR = HERE / "raw" / "audio"
SEG_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "en-US-AndrewNeural"

SEGMENTS = [
    ("01_intro", "Welcome to SaigonBite, TeamG4's cloud-kitchen food delivery platform for Ho Chi Minh City, built with ASP.NET Core MVC, Entity Framework Core, and Bootstrap 5. It serves both Local Customers and Foreign Tourists, with live English and Vietnamese localisation."),
    ("02_hubs_brands", "On the Hubs and Menu boards, real-time kitchen load is derived strictly from Confirmed and Preparing orders. Hubs below thirty percent grant the Quiet Kitchen discount, while hubs at ninety percent or above refuse new orders under BR8. Administrators can manage brands, menus, hubs, capacities, and vouchers with full CRUD and soft deletion."),
    ("03_local_checkout", "Now a Local Customer signs in by mobile number, selects Ben Thanh Hub, and adds items to the basket. Checkout computes the nine-step BR10 price breakdown inside pure PricingEngine code, rounding once at the end. Under BR13 and the Week 5 ZaloPay Change Request, Local Customers see MoMo, VNPay, ZaloPay, and Cash on Delivery."),
    ("04_place_edit", "Placing the order snapshots the timestamp, hub load, and heavy-rain flag for BR17 reproducibility. While the order remains in Placed status, the customer can edit item quantities and re-price cleanly using the stored placement snapshot."),
    ("05_kitchen_shipper", "Next, Kitchen Staff advance the order through Confirmed, Preparing, and Ready, writing every transition to the OrderStatusHistory audit trail. An administrator assigns a shipper, and the shipper moves the order to Out for Delivery, confirms cash collection per BR14, and marks it Delivered."),
    ("06_tourist", "Now a Foreign Tourist signs in with passport and email identity. On checkout, the tourist enters a hotel name and room number, and BR13 filters payment choices exclusively to Apple Pay, PayPal, and Cash on Delivery."),
    ("07_reports_dashboard", "In the Admin portal, we verify both mandatory reports and the Tier 4 interactive dashboard: R1 Revenue by brand category and payment method excluding Cancelled and Failed orders, R2 Hub Utilization with average preparation times and Quiet Kitchen counts, plus live Chart.js charts and the BR5 heavy-rain toggle."),
    ("08_qa_close", "Finally, all 142 automated C# unit and integration tests and 61 Playwright end-to-end checks pass with zero errors, verifying every business rule from BR1 through BR18. Thank you for watching."),
]


async def synth_all():
    meta = []
    for key, text in SEGMENTS:
        mp3 = SEG_DIR / f"{key}.mp3"
        comm = edge_tts.Communicate(text, VOICE, rate="+4%")
        await comm.save(str(mp3))
        probe = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mp3)],
            text=True,
        ).strip()
        dur_ms = int(round(float(probe) * 1000))
        meta.append({"id": key, "file": str(mp3), "durationMs": dur_ms, "text": text})
        print(f"Synthesised {key}: {dur_ms} ms")
    (SEG_DIR / "segments.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(synth_all())
