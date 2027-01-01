using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using HarmonyLib;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Reflection.Patching;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Generators.Bot;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;
using SPTarkov.Server.Core.Services.Modding.Custom;
using SPTarkov.Server.Core.Services.Ragfair;
using SPTarkov.Server.Core.Utils.Cloners;
using Path = System.IO.Path;
using Range = SemanticVersioning.Range;

namespace DripOrDrown;

public record ModMetaData : IModMetadata
{
    public string ModGuid { get; init; } = "com.northforgedev.dripordrown.backpacks";
    public string Name { get; init; } = "Drip Or Drown - Backpacks";
    public string Author { get; init; } = "NorthForgeDev";
    public SemanticVersioning.Version Version { get; init; } = new("0.4.0");
    public Range SptVersion { get; init; } = new("~5.0.0");
    public string License { get; init; } = "CC BY-NC-SA 4.0";
    public bool HasPrepatcher { get; init; }
    public List<string>? Contributors { get; init; }
    public List<string>? Incompatibilities { get; init; }
    public Dictionary<string, Range>? ModDependencies { get; init; }
    public string? Url { get; init; }
}

/// <summary>One new color of one of the game's own items.</summary>
/// <param name="Id">ID of the new item. Never change it: characters own items by it.</param>
/// <param name="Original">The game's item it is a copy of.</param>
/// <param name="Cut">The color in the original's name, such as " (Black)".</param>
/// <param name="Label">The new color's name.</param>
/// <param name="Bundle">Key of its model file in bundles.json.</param>
internal record NewColor(string Id, string Original, string Cut, string Label, string Bundle);

/// <summary>The list in db/gear.json, written by tools/build_mod.py, and what of it is in the game.</summary>
internal static class Variants
{
    private static Dictionary<MongoId, MongoId> _originals = [];

    /// <summary>Original, and its new colors.</summary>
    public static Dictionary<MongoId, MongoId[]> ByOriginal { get; private set; } = [];

    public static List<NewColor> Read()
    {
        var folder = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)!;
        return JsonSerializer.Deserialize<List<NewColor>>(File.ReadAllText(Path.Join(folder, "db", "gear.json")))!;
    }

    public static void Use(IEnumerable<NewColor> made)
    {
        _originals = made.ToDictionary(color => new MongoId(color.Id), color => new MongoId(color.Original));
        ByOriginal = _originals.GroupBy(pair => pair.Value, pair => pair.Key).ToDictionary(group => group.Key, group => group.ToArray());
    }

    public static MongoId OriginalOf(MongoId item) => _originals.GetValueOrDefault(item, item);
}

/// <summary>
/// Makes the items, with nothing but SPT itself. Each is a copy of its original as it is at that moment, so it also gets what other
/// mods changed on the original (size, weight, extra slots). For that it runs after the other mods, just before the server reads
/// the handbook.
/// </summary>
[Injectable(TypePriority = OnLoadOrder.HandbookCallbacks - 1)]
public class GearLoader(CustomItemService items, TemplateTable templates, LocaleTable locales, ISptLogger<GearLoader> logger) : IOnLoad
{
    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        var made = Variants.Read().Where(Make).ToList();
        Variants.Use(made);
        AllowWhereOriginalIs();
        new BotColors().Enable();
        new PlayerScavColors().Enable();
        new FleaPrice().Enable();
        new DynamicPrice().Enable();
        logger.Success($"Drip Or Drown: {made.Count} items added.");
        return Task.CompletedTask;
    }

    private bool Make(NewColor color)
    {
        MongoId id = new(color.Id), original = new(color.Original);
        var handbook = templates.Handbook.Items.FirstOrDefault(item => item.Id == original);
        if (!templates.Items.TryGetValue(original, out var template) || handbook is null)
        {
            logger.Warning($"Drip Or Drown: {color.Label} left out, its original {color.Original} is not in the game.");
            return false;
        }

        var result = items.CreateItemFromClone(new NewItemFromCloneDetails
        {
            ItemTplToClone = original,
            NewId = id,
            NewItemName = Path.GetFileNameWithoutExtension(color.Bundle),
            ParentId = template.Parent,
            HandbookParentId = handbook.ParentId.ToString(),
            HandbookPriceRoubles = handbook.Price,
            AddToHandbook = true,
            FleaPriceRoubles = templates.Prices.TryGetValue(original, out var price) ? price : handbook.Price,
            AddToFleaPriceDb = true,
            Locales = []
        }, Assembly.GetExecutingAssembly());
        if (result.Success != true)
        {
            logger.Error($"Drip Or Drown: {color.Label} of {color.Original} failed: {string.Join(", ", result.Errors ?? [])}");
            return false;
        }

        var properties = templates.Items[id].Properties!;
        properties.Prefab = new Prefab { Path = color.Bundle, Rcid = "" };
        // Also for originals that players can't sell there: until there is another way to get them, the flea is it.
        properties.CanSellOnRagfair = true;
        foreach (var slot in (properties.Slots ?? []).Concat(properties.Chambers ?? []).Concat(properties.Cartridges ?? []))
        {
            slot.Id = PartId(id, slot.Id.ToString());
            slot.Parent = id;
        }

        foreach (var grid in properties.Grids ?? [])
        {
            grid.Id = PartId(id, grid.Id).ToString();
            grid.Parent = id.ToString();
        }

        foreach (var language in locales.Global.Values)
        {
            language.AddTransformer(texts =>
            {
                if (texts is not null)
                {
                    var name = texts.GetValueOrDefault($"{original} Name") ?? "";
                    texts[$"{id} Name"] = name.Contains(color.Cut) ? name.Replace(color.Cut, $" ({color.Label})") : $"{name} ({color.Label})";
                    texts[$"{id} ShortName"] = texts.GetValueOrDefault($"{original} ShortName") ?? "";
                    texts[$"{id} Description"] = $"{texts.GetValueOrDefault($"{original} Description")} {color.Label} version.";
                }

                return texts;
            });
        }

        return true;
    }

    /// <summary>Whatever takes, refuses or clashes with an original by name does the same with its new colors.</summary>
    private void AllowWhereOriginalIs()
    {
        foreach (var properties in templates.Items.Values.Select(item => item.Properties).OfType<TemplateItemProperties>())
        {
            Extend(properties.ConflictingItems);
            foreach (var filter in (properties.Slots ?? []).Concat(properties.Chambers ?? []).Concat(properties.Cartridges ?? []).SelectMany(slot => slot.Properties?.Filters ?? []))
            {
                Extend(filter.Filter);
            }

            foreach (var filter in (properties.Grids ?? []).SelectMany(grid => grid.Properties?.Filters ?? []))
            {
                Extend(filter.Filter);
                Extend(filter.ExcludedFilter);
            }
        }
    }

    private static void Extend(HashSet<MongoId>? list)
    {
        if (list is null || list.Count == 0)
        {
            return;
        }

        foreach (var (original, colors) in Variants.ByOriginal)
        {
            if (list.Contains(original))
            {
                list.UnionWith(colors);
            }
        }
    }

    private static MongoId PartId(MongoId item, string? original) => Ids.From($"part:{item}:{original}");
}

/// <summary>IDs that come out the same every time the server starts.</summary>
internal static class Ids
{
    public static MongoId From(string text) =>
        new(Convert.ToHexString(MD5.HashData(Encoding.UTF8.GetBytes($"DripOrDrown:{text}"))).ToLowerInvariant()[..24]);
}

/// <summary>
/// Every trader who sells an original sells the new colors on the same terms: price or barter, loyalty level, stock, buy limit and
/// quest lock. Runs after all mods have added their traders and offers, and before the server takes its copy of the offers.
/// </summary>
[Injectable(TypePriority = OnLoadOrder.TraderCallbacks - 1)]
public class OfferLoader(TradersTable traders, ICloner cloner, ISptLogger<OfferLoader> logger) : IOnLoad
{
    // Fence's offers are made up by the server from all items.
    private static readonly MongoId Fence = new("579dc571d53a0658a154fbec");

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        var added = 0;
        foreach (var (id, trader) in traders)
        {
            if (id == Fence || trader?.Assort?.Items is null)
            {
                continue;
            }

            foreach (var offer in trader.Assort.Items.Where(item => item.ParentId == "hideout" && Variants.ByOriginal.ContainsKey(item.Template)).ToList())
            {
                foreach (var variant in Variants.ByOriginal[offer.Template])
                {
                    added += Copy(trader, offer, variant) ? 1 : 0;
                }
            }
        }

        logger.Success($"Drip Or Drown: {added} trader offers copied from the originals.");
        return Task.CompletedTask;
    }

    private bool Copy(Trader trader, Item offer, MongoId variant)
    {
        var assort = trader.Assort;
        if (!assort.BarterScheme.TryGetValue(offer.Id, out var price) || !assort.LoyalLevelItems.TryGetValue(offer.Id, out var level))
        {
            return false;
        }

        // The offer and everything attached to it, under IDs that stay the same every time the server starts.
        var ids = new Dictionary<string, MongoId> { [offer.Id.ToString()] = NewId(variant, offer.Id) };
        var parts = new List<Item> { offer };
        for (var i = 0; i < parts.Count; i++)
        {
            foreach (var child in assort.Items.Where(item => item.ParentId == parts[i].Id.ToString()))
            {
                ids[child.Id.ToString()] = NewId(variant, child.Id);
                parts.Add(child);
            }
        }

        foreach (var part in parts)
        {
            var copy = cloner.Clone(part)!;
            copy.Id = ids[part.Id.ToString()];
            if (part == offer)
            {
                copy.Template = variant;
            }
            else
            {
                copy.ParentId = ids[part.ParentId!].ToString();
            }

            assort.Items.Add(copy);
        }

        var newOffer = ids[offer.Id.ToString()];
        assort.BarterScheme[newOffer] = cloner.Clone(price)!;
        assort.LoyalLevelItems[newOffer] = level;
        foreach (var locks in trader.QuestAssort?.Values.AsEnumerable() ?? [])
        {
            if (locks.TryGetValue(offer.Id, out var quest))
            {
                locks[newOffer] = quest;
            }
        }

        return true;
    }

    private static MongoId NewId(MongoId variant, MongoId original) => Ids.From($"offer:{variant}:{original}");
}

/// <summary>
/// A bot that was given an original may wear it in any of its colors, each as likely as the others. Working on the finished bot
/// leaves the odds of getting that model as they were, whichever mod picks the gear.
/// </summary>
internal static class ColorRoll
{
    public static void Apply(BotBaseInventory? inventory)
    {
        foreach (var item in inventory?.Items ?? [])
        {
            if (Variants.ByOriginal.TryGetValue(item.Template, out var colors))
            {
                var pick = Random.Shared.Next(colors.Length + 1);
                if (pick < colors.Length)
                {
                    item.Template = colors[pick];
                }
            }
        }
    }
}

public class BotColors : AbstractPatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(BotGenerator), nameof(BotGenerator.PrepareAndGenerateBot));

    [PatchPostfix]
    public static void Postfix(BotBase __result) => ColorRoll.Apply(__result?.Inventory);
}

public class PlayerScavColors : AbstractPatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(BotGenerator), nameof(BotGenerator.GeneratePlayerScav));

    [PatchPostfix]
    public static void Postfix(PmcData __result) => ColorRoll.Apply(__result?.Inventory);
}

/// <summary>
/// A new color is worth what its original is worth right now. Asked for at the moment of pricing, because flea mods keep changing
/// the original's price while the server runs and do not know our items.
/// </summary>
public class FleaPrice : AbstractPatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(RagfairPriceService), nameof(RagfairPriceService.GetFleaPriceForItem));

    [PatchPrefix]
    public static void Prefix(ref MongoId tplId) => tplId = Variants.OriginalOf(tplId);
}

public class DynamicPrice : AbstractPatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(RagfairPriceService), nameof(RagfairPriceService.GetDynamicPriceForItem));

    [PatchPrefix]
    public static void Prefix(ref MongoId itemTpl) => itemTpl = Variants.OriginalOf(itemTpl);
}
