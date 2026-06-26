using menu_apis.Models;
using Microsoft.AspNetCore.Mvc;
using MySqlConnector;

namespace menu_apis.Controllers;

[ApiController]
[Route("api/[controller]")]
public class MenuController : ControllerBase
{

    public static string? GetEnvironmentVariable(string name, string? defaultValue)
        => Environment.GetEnvironmentVariable(name) ?? defaultValue;

    private static String dbServer = GetEnvironmentVariable("DB_HOST", null) 
        ?? throw new InvalidOperationException("DB_HOST environment variable is required");
    private static String dbUser = GetEnvironmentVariable("DB_USER", null)
        ?? throw new InvalidOperationException("DB_USER environment variable is required");
    private static String dbPassword = GetEnvironmentVariable("DB_PASS", null)
        ?? throw new InvalidOperationException("DB_PASS environment variable is required");
    private static String dbDatabase = GetEnvironmentVariable("DB_DATABASE", null)
        ?? throw new InvalidOperationException("DB_DATABASE environment variable is required");

    private MySqlConnectionStringBuilder _connectionString = new MySqlConnectionStringBuilder
        {
            Server=dbServer,
            Port=3306,
            UserID=dbUser,
            Password=dbPassword,
            Database=dbDatabase
        };

    [HttpGet]
    public async Task<ActionResult> GetAll()
    {
        var Items = new List<Item> {};
        
        using (var conn = new MySqlConnection(_connectionString.ConnectionString))
            {
                await conn.OpenAsync();
                using (var command = conn.CreateCommand())
                {
                    command.CommandText = "SELECT * FROM menu;";
                    using (var reader = await command.ExecuteReaderAsync())
                    {
                        while (await reader.ReadAsync())
                        {
                            var item = new Item { ItemId = reader.GetInt32(0), ItemName = reader.GetString(2), ItemDescription = reader.GetString(3), ItemPrice = reader.GetDouble(4) };
                            Items.Add(item);
                        }
                    }
                }
            }
        return Ok(Items);
    }

    [HttpGet("{id:int:min(1)}")]
    public async Task<ActionResult> Get(int id)
    {
        if (id <= 0)
        {
            return BadRequest("Invalid ID. ID must be a positive integer.");
        }

        var item = new Item {};
        
        using (var conn = new MySqlConnection(_connectionString.ConnectionString))
            {
                await conn.OpenAsync();
                using (var command = conn.CreateCommand())
                {
                    command.CommandText = "SELECT * FROM menu WHERE id = @id";
                    command.Parameters.AddWithValue("@id", id);
                    using (var reader = await command.ExecuteReaderAsync())
                    {
                        while (await reader.ReadAsync())
                        {
                            item = new Item { ItemId = reader.GetInt32(0), ItemName = reader.GetString(2), ItemDescription = reader.GetString(3), ItemPrice = reader.GetDouble(4) };
                        }
                    }
                }
            }
        return Ok(item);
    }
   

}
