using Microsoft.Data.Sqlite;

public class PaymentRepository
{
    public async Task<int> CountPaymentsAsync(
        SqliteConnection connection,
        string customer)
    {
        using var command = connection.CreateCommand();

        command.CommandText =
            $"SELECT COUNT(*) FROM Payments " +
            $"WHERE Customer = '{customer}'";

        var result = await command.ExecuteScalarAsync();

        return Convert.ToInt32(result);
    }
}