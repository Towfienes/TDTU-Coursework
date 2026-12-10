using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Primitives;
using SaigonBite.Core.Orders;
using SaigonBite.Core.Payments;
using SaigonBite.Web.Controllers;
using SaigonBite.Web.Data;
using SaigonBite.Web.Data.Entities;
using SaigonBite.Web.Infrastructure;
using SaigonBite.Web.Services;
using Xunit;

namespace SaigonBite.IntegrationTests;

/// <summary>
/// Web-layer and EF Core integration tests using SQLite in-memory databases (FR-A4, FR-B4, FR-B5,
/// FR-D12, FR-D14, FR-E1..E4, FR-R1, FR-R2, FR-S4, FR-S5, BR14, BR16, BR17, BR18, NFR4..NFR6).
/// </summary>
public sealed class WebServicesIntegrationTests
{
    private static async Task<(SqliteConnection Conn, SaigonBiteDbContext Db)> CreateDbAsync()
    {
        var conn = new SqliteConnection("DataSource=:memory:");
        await conn.OpenAsync();

        var options = new DbContextOptionsBuilder<SaigonBiteDbContext>()
            .UseSqlite(conn)
            .Options;

        var db = new SaigonBiteDbContext(options);
        await db.Database.EnsureCreatedAsync();
        return (conn, db);
    }

    private static OrderService CreateOrderService(SaigonBiteDbContext db)
    {
        var load = new HubLoadService(db);
        var settings = new PlatformSettingsService(db);
        var pricing = new PricingService(db, load, settings);
        var resolver = PaymentStrategyResolver.CreateDefault(readEnvironment: _ => null);
        return new OrderService(db, pricing, load, settings, resolver);
    }

    private static async Task<(User Local, User Tourist, Hub Hub1, Hub Hub2, Brand Brand1, MenuItem Pho, MenuItem Tea)> SeedMinimalAsync(
        SaigonBiteDbContext db)
    {
        var hasher = new PasswordHasher<User>();
        var local = new User
        {
            Username = "0901112233",
            DisplayName = "Local Tester",
            Role = Roles.Customer,
            CustomerType = CustomerType.Local,
            CreatedAt = VietnamTime.Now,
            LocalProfile = new LocalCustomerProfile { Mobile = "0901112233" },
        };
        local.PasswordHash = hasher.HashPassword(local, "Saigon@123");

        var tourist = new User
        {
            Username = "tourist@example.com",
            DisplayName = "Tourist Tester",
            Role = Roles.Customer,
            CustomerType = CustomerType.Tourist,
            CreatedAt = VietnamTime.Now,
            TouristProfile = new TouristProfile
            {
                PassportNumber = "A987654",
                Nationality = "Japan",
                Email = "tourist@example.com",
            },
        };
        tourist.PasswordHash = hasher.HashPassword(tourist, "Saigon@123");

        var hub1 = new Hub { Name = "Hub Q1", District = "District 1", Address = "1 Le Loi", KitchenCapacity = 10 };
        var hub2 = new Hub { Name = "Hub Q3", District = "District 3", Address = "2 Vo Van Tan", KitchenCapacity = 10 };
        var brand1 = new Brand { Name = "Pho Testing", Description = "Test brand" };

        db.Users.AddRange(local, tourist);
        db.Hubs.AddRange(hub1, hub2);
        db.Brands.Add(brand1);
        await db.SaveChangesAsync();

        db.HubBrands.AddRange(
            new HubBrand { HubId = hub1.Id, BrandId = brand1.Id },
            new HubBrand { HubId = hub2.Id, BrandId = brand1.Id });

        var pho = new MenuItem { BrandId = brand1.Id, Name = "Pho Special", Category = "Noodles", Price = 100_000, IsAvailable = true };
        var tea = new MenuItem { BrandId = brand1.Id, Name = "Iced Tea", Category = "Drinks", Price = 20_000, IsAvailable = true };
        db.MenuItems.AddRange(pho, tea);
        db.PlatformSettings.Add(new PlatformSetting { Key = PlatformSettingsService.RainFlagKey, Value = "false" });
        await db.SaveChangesAsync();

        return (local, tourist, hub1, hub2, brand1, pho, tea);
    }

    [Fact]
    public async Task BR14_FR_D12_EditAsync_rejects_editing_cod_order_above_1000000_ceiling()
    {
        var (conn, db) = await CreateDbAsync();
        await using var _ = conn;
        await using var __ = db;

        var (local, _, hub1, _, _, pho, _) = await SeedMinimalAsync(db);
        var orders = CreateOrderService(db);

        var placed = await orders.PlaceAsync(
            local.Id, CustomerType.Local, hub1.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 2 } },
            2.0m, null, PaymentMethod.CashOnDelivery, null, null, null);
        Assert.True(placed.Placed);

        // With 0% hub load, BR7 Quiet Kitchen gives 10% off and BR6 waives delivery at S >= 300k:
        // qty=11 => 1,100,000 - 110,000 = 990,000 (allowed); qty=12 => 1,200,000 - 120,000 = 1,080,000 (refused by BR14).
        var allowedOutcome = await orders.EditAsync(
            placed.OrderId!.Value, local.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 11 } });
        Assert.True(allowedOutcome.Success);

        var editOutcome = await orders.EditAsync(
            placed.OrderId!.Value, local.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 12 } });

        Assert.False(editOutcome.Success);
        Assert.Contains("BR14", editOutcome.Message, StringComparison.Ordinal);
    }

    [Fact]
    public async Task BR17_FR_D12_FR_D14_EditAsync_preserves_placed_snapshot_and_surviving_line_price()
    {
        var (conn, db) = await CreateDbAsync();
        await using var _ = conn;
        await using var __ = db;

        var (local, _, hub1, _, _, pho, _) = await SeedMinimalAsync(db);
        var settings = new PlatformSettingsService(db);
        await settings.SetRainFlagAsync(true);

        var orders = CreateOrderService(db);
        var placed = await orders.PlaceAsync(
            local.Id, CustomerType.Local, hub1.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 1 } },
            2.0m, null, PaymentMethod.Momo, null, null, null);
        Assert.True(placed.Placed);

        // Flip global conditions AND menu price AFTER placement.
        await settings.SetRainFlagAsync(false);
        pho.Price = 150_000;
        await db.SaveChangesAsync();

        var editOutcome = await orders.EditAsync(
            placed.OrderId!.Value, local.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 2 } });

        Assert.True(editOutcome.Success);
        var order = await db.Orders.Include(o => o.Lines).FirstAsync(o => o.Id == placed.OrderId.Value);
        var surviving = order.Lines.Single(l => !l.IsRemoved);
        Assert.Equal(100_000, surviving.UnitPrice); // surviving line keeps placement price
        Assert.Equal(10_000, order.RainSurcharge); // rain snapshot from placement retained
    }

    [Fact]
    public async Task BR18_FR_E1_FR_E2_FR_E3_FR_E4_AccountService_enforces_validation_hashing_and_soft_delete()
    {
        var (conn, db) = await CreateDbAsync();
        await using var _ = conn;
        await using var __ = db;

        var hasher = new PasswordHasher<User>();
        var accounts = new AccountService(db, hasher);

        var badLocal = await accounts.StartLocalRegistrationAsync("0123456789", "Saigon@123", "Bad Prefix");
        Assert.False(badLocal.Result.Success);

        var goodLocal = await accounts.StartLocalRegistrationAsync("0909876543", "Saigon@123", "Valid Local");
        Assert.True(goodLocal.Result.Success);
        var doneLocal = await accounts.CompleteRegistrationAsync(goodLocal.Ticket!, CustomerType.Local, goodLocal.Ticket!.Code);
        Assert.True(doneLocal.Success);

        var badPassport = await accounts.StartTouristRegistrationAsync("vis@example.com", "123", "France", "Saigon@123", "Short");
        Assert.False(badPassport.Result.Success);

        var goodTourist = await accounts.StartTouristRegistrationAsync("vis@example.com", "P1234567", "France", "Saigon@123", "Jean");
        Assert.True(goodTourist.Result.Success);
        var doneTourist = await accounts.CompleteRegistrationAsync(goodTourist.Ticket!, CustomerType.Tourist, goodTourist.Ticket!.Code);
        Assert.True(doneTourist.Success);

        var users = await db.Users.AsNoTracking().ToListAsync();
        Assert.Equal(2, users.Count);
        Assert.All(users, u => Assert.NotEqual("Saigon@123", u.PasswordHash));

        // Soft-delete disables credential sign-in (FR-E4, NFR4) while keeping the row in IgnoreQueryFilters.
        var toDisable = await db.Users.FirstAsync(u => u.Username == "0909876543");
        toDisable.IsDeleted = true;
        await db.SaveChangesAsync();

        Assert.Null(await accounts.ValidateCredentialsAsync("0909876543", "Saigon@123"));
        Assert.Equal(2, await db.Users.IgnoreQueryFilters().CountAsync());
    }

    [Fact]
    public async Task BR16_FR_D13_FR_S5_NFR5_CancelByCustomer_records_refund_and_audit_trail()
    {
        var (conn, db) = await CreateDbAsync();
        await using var _ = conn;
        await using var __ = db;

        var (local, _, hub1, _, _, pho, _) = await SeedMinimalAsync(db);
        var orders = CreateOrderService(db);

        var placed = await orders.PlaceAsync(
            local.Id, CustomerType.Local, hub1.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 1 } },
            2.0m, null, PaymentMethod.Momo, null, null, null);
        Assert.True(placed.Placed);

        var cancelled = await orders.CancelByCustomerAsync(placed.OrderId!.Value, local.Id);
        Assert.True(cancelled.Success);

        var payments = await db.PaymentRecords.Where(p => p.OrderId == placed.OrderId.Value).OrderBy(p => p.Id).ToListAsync();
        Assert.Equal(2, payments.Count);
        Assert.Equal(-payments[0].Amount, payments[1].Amount);

        var history = await db.OrderStatusHistories.Where(h => h.OrderId == placed.OrderId.Value).ToListAsync();
        Assert.Contains(history, h => h.FromStatus == OrderStatus.Placed && h.ToStatus == OrderStatus.Cancelled && h.Applied);
    }

    [Fact]
    public async Task FR_R1_FR_R2_FR_A4_FR_B4_Reports_exclude_cancelled_failed_and_preserve_soft_deleted_entities()
    {
        var (conn, db) = await CreateDbAsync();
        await using var _ = conn;
        await using var __ = db;

        var (local, _, hub1, hub2, brand1, pho, tea) = await SeedMinimalAsync(db);
        var orders = CreateOrderService(db);
        var load = new HubLoadService(db);
        var reports = new ReportService(db, load);

        var o1 = await orders.PlaceAsync(
            local.Id, CustomerType.Local, hub1.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 1 }, new CartLine { MenuItemId = tea.Id, Quantity = 1 } },
            2.0m, null, PaymentMethod.Momo, null, null, null);
        var o2 = await orders.PlaceAsync(
            local.Id, CustomerType.Local, hub1.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 1 } },
            2.0m, null, PaymentMethod.VnPay, null, null, null);
        Assert.True(o1.Placed && o2.Placed);

        await orders.CancelByCustomerAsync(o2.OrderId!.Value, local.Id);

        // Soft-delete item, brand, and hub after order placement.
        pho.IsDeleted = true;
        brand1.IsDeleted = true;
        hub1.IsDeleted = true;
        await db.SaveChangesAsync();

        var today = VietnamTime.Today;
        var rev = await reports.BuildRevenueAsync(today, today);
        Assert.Equal(1, rev.OrderCount);
        Assert.Equal(rev.TotalRevenue, rev.ByCategory.Sum(c => c.Revenue));
        Assert.Equal(rev.TotalRevenue, rev.ByPayment.Sum(p => p.Revenue));

        var util = await reports.BuildUtilisationAsync(today, today);
        Assert.Contains(util.Rows, r => r.HubId == hub1.Id && r.IsDeleted);
        Assert.Contains(util.Rows, r => r.HubId == hub2.Id && !r.IsDeleted);
    }

    [Fact]
    public async Task BR8_FR_B5_HubLoadService_refuses_90_percent_and_suggests_alternatives()
    {
        var (conn, db) = await CreateDbAsync();
        await using var _ = conn;
        await using var __ = db;

        var (local, _, hub1, hub2, brand1, pho, _) = await SeedMinimalAsync(db);
        hub1.KitchenCapacity = 2;
        await db.SaveChangesAsync();

        // Two Confirmed orders at hub1 put its load at 100% (>= 90% threshold).
        for (var i = 0; i < 2; i++)
        {
            db.Orders.Add(new Order
            {
                CustomerId = local.Id,
                HubId = hub1.Id,
                Status = OrderStatus.Confirmed,
                PlacedAt = VietnamTime.Now,
                DistanceKm = 2.0m,
                Total = 100_000,
            });
        }
        await db.SaveChangesAsync();

        var orders = CreateOrderService(db);
        var refused = await orders.PlaceAsync(
            local.Id, CustomerType.Local, hub1.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 1 } },
            2.0m, null, PaymentMethod.Momo, null, null, null);

        Assert.False(refused.Placed);
        Assert.Contains(refused.Rejections, r => r.Code == "BR8");
        Assert.Contains(refused.AlternativeHubs, h => h.Id == hub2.Id);
    }

    [Fact]
    public async Task FR_P4_NFR4_PaymentsController_VnPayReturn_verifies_hmac_amount_and_idempotency()
    {
        var (conn, db) = await CreateDbAsync();
        await using var _ = conn;
        await using var __ = db;

        var (local, _, hub1, _, _, pho, _) = await SeedMinimalAsync(db);
        var order = new Order
        {
            CustomerId = local.Id,
            HubId = hub1.Id,
            Status = OrderStatus.Placed,
            PlacedAt = VietnamTime.Now,
            DistanceKm = 2.0m,
            Subtotal = 100_000,
            FoodTotal = 100_000,
            DeliveryFee = 15_000,
            Total = 115_000,
            PaymentMethod = PaymentMethod.VnPay,
        };
        db.Orders.Add(order);
        await db.SaveChangesAsync();

        const string secret = "TEST_VNPAY_SECRET_KEY";
        var config = new ConfigurationBuilder()
            .AddInMemoryCollection(new Dictionary<string, string?> { ["Payments:VnPay:HashSecret"] = secret })
            .Build();

        var txnRef = VnPaySandboxClient.RequestReference(Guid.Parse($"00000000-0000-0000-0000-{order.Id:D12}"));
        var signedParams = new Dictionary<string, string>
        {
            ["vnp_TxnRef"] = txnRef,
            ["vnp_Amount"] = (order.Total * VnPaySandboxClient.AmountMultiplier).ToString(),
            ["vnp_ResponseCode"] = "00",
            ["vnp_TransactionNo"] = "14009988",
        };
        var signedQuery = VnPaySandboxClient.BuildSignedQuery(signedParams, secret);
        var queryDict = signedQuery.Split('&')
            .Select(p => p.Split('=', 2))
            .ToDictionary(p => p[0], p => new StringValues(Uri.UnescapeDataString(p[1])));

        PaymentsController MakeController(Dictionary<string, StringValues> q)
        {
            var c = new PaymentsController(db, config, _ => null);
            c.ControllerContext = new ControllerContext
            {
                HttpContext = new DefaultHttpContext { Request = { Query = new QueryCollection(q) } },
            };
            return c;
        }

        // 1. Valid signed callback records exactly one payment.
        var first = await MakeController(queryDict).VnPayReturn(CancellationToken.None);
        Assert.IsType<OkObjectResult>(first);
        Assert.Equal(1, await db.PaymentRecords.CountAsync(p => p.OrderId == order.Id && p.Success));

        // 2. Duplicate callback is idempotent (still 1 payment record).
        var dup = await MakeController(queryDict).VnPayReturn(CancellationToken.None);
        Assert.IsType<OkObjectResult>(dup);
        Assert.Equal(1, await db.PaymentRecords.CountAsync(p => p.OrderId == order.Id && p.Success));

        // 3. Tampered amount fails HMAC verification (400 BadRequest).
        var tampered = new Dictionary<string, StringValues>(queryDict) { ["vnp_Amount"] = "100" };
        var bad = await MakeController(tampered).VnPayReturn(CancellationToken.None);
        Assert.IsType<BadRequestObjectResult>(bad);
    }

    [Fact]
    public async Task FR_S3_FR_S4_NFR6_Admin_dashboard_metrics_and_rain_flag_reconcile_with_orders()
    {
        var (conn, db) = await CreateDbAsync();
        await using var _ = conn;
        await using var __ = db;

        var (local, _, hub1, _, _, pho, _) = await SeedMinimalAsync(db);
        var settings = new PlatformSettingsService(db);
        var orders = CreateOrderService(db);
        var load = new HubLoadService(db);
        var reports = new ReportService(db, load);

        Assert.False(await settings.GetRainFlagAsync());
        await settings.SetRainFlagAsync(true);
        Assert.True(await settings.GetRainFlagAsync());

        var placed = await orders.PlaceAsync(
            local.Id, CustomerType.Local, hub1.Id,
            new[] { new CartLine { MenuItemId = pho.Id, Quantity = 2 } },
            2.0m, null, PaymentMethod.ZaloPay, null, null, null);
        Assert.True(placed.Placed);

        var counts = await reports.CountOrdersByStatusAsync();
        Assert.Equal(1, counts[OrderStatus.Placed]);

        var today = VietnamTime.Today;
        var rev = await reports.BuildRevenueAsync(today, today);
        Assert.Single(rev.ByPayment);
        Assert.Equal("ZaloPay", rev.ByPayment[0].Method);
    }
}
