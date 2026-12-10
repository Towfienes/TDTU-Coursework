using System.Globalization;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using SaigonBite.Core.Payments;
using SaigonBite.Web.Data;
using SaigonBite.Web.Data.Entities;
using SaigonBite.Web.Infrastructure;

namespace SaigonBite.Web.Controllers;

/// <summary>
/// VNPay sandbox return callback handler (Tier 4, FR-P3, FR-P4, NFR4, NFR5).
/// </summary>
public class PaymentsController : Controller
{
    private readonly SaigonBiteDbContext _db;
    private readonly IConfiguration _config;
    private readonly Func<string, string?> _readEnvironment;

    /// <summary>Creates the controller.</summary>
    public PaymentsController(
        SaigonBiteDbContext db,
        IConfiguration config,
        Func<string, string?>? readEnvironment = null)
    {
        _db = db;
        _config = config;
        _readEnvironment = readEnvironment ?? Environment.GetEnvironmentVariable;
    }

    /// <summary>
    /// Verifies the VNPay HMAC-SHA512 return URL callback, validates order and amount, and handles
    /// duplicate callbacks idempotently.
    /// </summary>
    [AllowAnonymous]
    [HttpGet("/payments/vnpay-return")]
    public async Task<IActionResult> VnPayReturn(CancellationToken cancellationToken)
    {
        var secret = VnPaySandboxConfig.FromEnvironment(_readEnvironment)?.HashSecret
                     ?? _config["Payments:VnPay:HashSecret"];
        if (string.IsNullOrWhiteSpace(secret))
        {
            return BadRequest("VNPay sandbox hash secret is not configured.");
        }

        var parameters = Request.Query.ToDictionary(
            kv => kv.Key,
            kv => kv.Value.ToString(),
            StringComparer.Ordinal);

        if (!VnPaySandboxClient.TryVerifyReturnUrl(parameters, secret, out var responseCode))
        {
            return BadRequest("Invalid VNPay signature (FR-P4, NFR4).");
        }

        if (!parameters.TryGetValue("vnp_TxnRef", out var txnRef) || !TryParseOrderId(txnRef, out var orderId))
        {
            return BadRequest("Invalid VNPay transaction reference.");
        }

        var order = await _db.Orders.FirstOrDefaultAsync(o => o.Id == orderId, cancellationToken);
        if (order is null)
        {
            return NotFound("Order not found.");
        }

        if (!parameters.TryGetValue("vnp_Amount", out var rawAmount)
            || !long.TryParse(rawAmount, NumberStyles.Integer, CultureInfo.InvariantCulture, out var wireAmount)
            || wireAmount != order.Total * VnPaySandboxClient.AmountMultiplier)
        {
            return BadRequest("VNPay amount mismatch (FR-P4).");
        }

        var gatewayRef = parameters.TryGetValue("vnp_TransactionNo", out var txNo) && !string.IsNullOrWhiteSpace(txNo)
            ? $"VNPAY-{txNo}"
            : $"VNPAY-{txnRef}";

        // Idempotency: duplicate return callbacks must never insert duplicate payment rows.
        var duplicate = await _db.PaymentRecords.AnyAsync(
            p => p.OrderId == order.Id && p.StrategyKey == VnPayStrategy.StrategyKey && p.Success && p.Amount == order.Total,
            cancellationToken);

        if (!duplicate)
        {
            var paid = string.Equals(responseCode, "00", StringComparison.Ordinal);
            _db.PaymentRecords.Add(new PaymentRecord
            {
                OrderId = order.Id,
                StrategyKey = VnPayStrategy.StrategyKey,
                Amount = order.Total,
                GatewayReference = paid ? gatewayRef : $"VNPAY-DECLINED-{responseCode ?? "ERR"}",
                Success = paid,
                CreatedAt = VietnamTime.Now,
            });
            await _db.SaveChangesAsync(cancellationToken);
        }

        return Ok(new
        {
            orderId = order.Id,
            responseCode,
            verified = true,
            idempotent = duplicate,
        });
    }

    private static bool TryParseOrderId(string txnRef, out int orderId)
    {
        orderId = 0;
        if (string.IsNullOrWhiteSpace(txnRef) || txnRef.Length < 12)
        {
            return false;
        }

        var tail = txnRef[^12..];
        return int.TryParse(tail, NumberStyles.Integer, CultureInfo.InvariantCulture, out orderId) && orderId > 0;
    }
}
