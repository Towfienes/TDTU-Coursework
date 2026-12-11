"""Generate distinct 3-speaker neural narration segments (Tien, Thanh, Phu) mapped by use-case ownership."""
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

HERE = Path(__file__).resolve().parent
SEG_DIR = HERE / "raw" / "audio"
SEG_DIR.mkdir(parents=True, exist_ok=True)

VOICES = {
    "Tien": "en-US-AndrewNeural",        # Ngô Lâm Tiến (524H0195) - Lead, UC-D, UC-C, QA
    "Thanh": "en-US-BrianNeural",        # Nguyễn Công Thành (524H0191) - UC-A, UC-E, R1 Revenue
    "Phu": "en-US-ChristopherNeural",    # Nguyễn Trọng Phú (524H0179) - UC-B, UC-F, R2, Week 5 CR
}

SEGMENTS = [
    (
        "01_tien_intro",
        "Tien",
        "Hello Mr. Trung. I am Ngo Lam Tien, representing TeamG4 alongside Thanh and Phu. "
        "We present SaigonBite, our Tier 4 cloud-kitchen platform built on ASP.NET Core MVC .NET 8, "
        "EF Core, and Bootstrap 5, supporting live English and Vietnamese localisation for both Local Customers and Foreign Tourists.",
    ),
    (
        "02_phu_uc_b_hubs",
        "Phu",
        "I am Nguyen Trong Phu, owner of Use Case B Hubs and Capacity. "
        "On the Hubs screen, kitchen load is derived live from Confirmed and Preparing orders. "
        "Hubs below thirty percent apply the ten percent Quiet Kitchen discount under BR7, "
        "while hubs at ninety percent or above refuse new orders under BR8.",
    ),
    (
        "03_thanh_uc_a_brands",
        "Thanh",
        "I am Nguyen Cong Thanh, owner of Use Case A Menu and Brands and Use Case E User Accounts. "
        "Items are scoped strictly per hub, administrators manage full CRUD and availability, "
        "and EF Core soft deletion hides removed dishes while preserving OrderLine snapshots for historical invoices and R1 revenue. "
        "Accounts use a single User discriminator for Local mobile or Tourist passport identities.",
    ),
    (
        "04_tien_uc_d_local",
        "Tien",
        "Back to me, Tien, for Use Case D Place and Manage Orders and Use Case C Vouchers. "
        "Local Customer Lan Nguyen signs in with her mobile number, selects Ben Thanh Hub, and adds dishes to her basket. "
        "Checkout runs our pure nine-step PricingEngine per BR10, rounds once at the end under BR11, "
        "and with the Week 5 ZaloPay Change Request exposes MoMo, VNPay, ZaloPay, and Cash on Delivery.",
    ),
    (
        "05_tien_edit_placed",
        "Tien",
        "Placing the order stores the BR17 snapshot: placement time, kitchen load, and heavy-rain flag. "
        "While the order stays in Placed status, the customer can edit item quantities and recalculate cleanly against that stored snapshot.",
    ),
    (
        "06_phu_uc_f_delivery",
        "Phu",
        "Now I take Use Case F Deliveries. Kitchen Staff advance the order through Confirmed, Preparing, and Ready, writing each transition to OrderStatusHistory. "
        "After Admin assigns a shipper, the shipper sets Out for Delivery, confirms cash collection under BR14, and marks the order Delivered.",
    ),
    (
        "07_tien_uc_d_tourist",
        "Tien",
        "Next is our Foreign Tourist path. Emma Wilson authenticates by passport and email, enters Rex Hotel Room 512 on Checkout, "
        "and BR13 filters payment choices exclusively to Apple Pay, PayPal, and Cash on Delivery.",
    ),
    (
        "08_thanh_r1_admin",
        "Thanh",
        "On the Admin reporting side, I verify R1 Revenue Report. Revenue aggregates by brand category and payment method across any chosen date range, "
        "strictly excluding Cancelled and Failed orders while reconciling directly with our interactive Chart.js dashboard.",
    ),
    (
        "09_phu_r2_cr_rain",
        "Phu",
        "Complementing R1, I verify R2 Hub Utilization and the BR5 Heavy-Rain control. R2 tracks orders handled, average Confirmed-to-Ready time, live load, "
        "and Quiet Kitchen counts. Turning on the Heavy-Rain toggle adds ten thousand dong only to new checkouts while our ZaloPay strategy added zero edits to existing payment classes.",
    ),
    (
        "10_tien_qa_close",
        "Tien",
        "Finally, across Use Case C Vouchers and full QA verification, all 142 automated C# unit and integration tests "
        "and 61 Playwright end-to-end assertions pass with zero errors, confirming 53 of 53 RTM requirements. Thank you for watching!",
    ),
]


async def synth_all():
    meta = []
    for key, speaker, text in SEGMENTS:
        mp3 = SEG_DIR / f"{key}.mp3"
        voice = VOICES[speaker]
        if not (mp3.exists() and mp3.stat().st_size > 10_000):
            for attempt in range(4):
                try:
                    comm = edge_tts.Communicate(text, voice, rate="+5%")
                    await comm.save(str(mp3))
                    break
                except Exception as ex:
                    if attempt == 3:
                        raise
                    print(f"Retry {attempt+1} for {key}: {ex}")
                    await asyncio.sleep(2 * (attempt + 1))
        probe = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mp3)],
            text=True,
        ).strip()
        dur_ms = int(round(float(probe) * 1000))
        meta.append({"id": key, "speaker": speaker, "voice": voice, "file": str(mp3), "durationMs": dur_ms, "text": text})
        print(f"Synthesised {key} ({speaker} -> {voice}): {dur_ms} ms")
    (SEG_DIR / "segments.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(synth_all())
