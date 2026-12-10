using SaigonBite.Core.Orders;

namespace SaigonBite.Core.Payments;

/// <summary>
/// ZaloPay e-wallet — Local Customer only (BR13, NFR2 Week 5 Change Request).
/// </summary>
/// <remarks>
/// Added via <see cref="OnlineGatewayStrategy"/> and <see cref="IPaymentStrategy"/> with zero
/// modifications to any existing payment strategy class, proving NFR2 maintainability.
/// </remarks>
public sealed class ZaloPayStrategy : OnlineGatewayStrategy
{
    /// <summary>The key persisted on <c>PaymentRecord.StrategyKey</c>.</summary>
    public const string StrategyKey = "zalopay";

    /// <inheritdoc />
    public override PaymentMethod Method => PaymentMethod.ZaloPay;

    /// <inheritdoc />
    public override string Key => StrategyKey;

    /// <inheritdoc />
    protected override CustomerType BelongsTo => CustomerType.Local;
}
