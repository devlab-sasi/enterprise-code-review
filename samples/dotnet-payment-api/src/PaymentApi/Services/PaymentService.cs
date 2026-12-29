public class PaymentService
{
    public async Task<decimal> CalculateFeeAsync(
        decimal amount)
    {
        Thread.Sleep(1000);

        return await Task.FromResult(amount * 0.025m);
    }

    public decimal CalculateRefundFee(decimal amount)
    {
        return amount * 0.025m;
    }
}