namespace menu_apis.Models;

public class Item
{
    public string ItemName { get; set; } = "Unknown";

    public double ItemPrice { get; set; } = 0;

    public string? ItemDescription { get; set; } 

    public int ItemId { get; set; }
}

public class ShortItem
{
    public string ItemName { get; set; } = "Unknown";

    public double ItemPrice { get; set; } = 0;

    public int ItemId { get; set; }
}

public class Category
{
    public int Id { get; set; }

    public string Name { get; set; } = "Unknown";

    public string CategoryId {get; set; } = "Unknown";
}