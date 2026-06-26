using menu_apis.Models;
using Microsoft.AspNetCore.Mvc;
using MySqlConnector;

namespace menu_apis.Controllers;

[ApiController]
[Route("api/[controller]")]
public class CategoryController : ControllerBase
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
        var Categories = new List<Category> {};
        
        using (var conn = new MySqlConnection(_connectionString.ConnectionString))
            {
                await conn.OpenAsync();
                using (var command = conn.CreateCommand())
                {
                    command.CommandText = "SELECT * FROM categories;";
                    using (var reader = await command.ExecuteReaderAsync())
                    {
                        while (await reader.ReadAsync())
                        {
                            var category = new Category { Id = reader.GetInt32(0), CategoryId = reader.GetString(1), Name = reader.GetString(2)};
                            Categories.Add(category);
                        }
                    }
                }
            }
        return Ok(Categories);
    }

    [HttpGet("{id:int:min(1)}")]
    public async Task<ActionResult> Get(int id)
    {
        if (id <= 0)
        {
            return BadRequest("Invalid ID. ID must be a positive integer.");
        }

        var Items = new List<ShortItem> {};
        using (var conn = new MySqlConnection(_connectionString.ConnectionString))
            {
                await conn.OpenAsync();
                using (var command = conn.CreateCommand())
                {
                    command.CommandText = "SELECT id, itemtitle, price FROM menu WHERE category = @id";
                    command.Parameters.AddWithValue("@id", id);
                    using (var reader = await command.ExecuteReaderAsync())
                    {
                        while (await reader.ReadAsync())
                        {
                            var item = new ShortItem { ItemId = reader.GetInt32(0), ItemName = reader.GetString(1), ItemPrice = reader.GetDouble(2) };
                            Items.Add(item);
                        }
                    }
                }
            }
        return Ok(Items);
    }
}
