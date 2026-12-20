from pathlib import Path

code = r'''
package com.spiderquest;

import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.block.Action;
import org.bukkit.event.player.*;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitRunnable;

import java.util.*;

public class SpiderQuest extends JavaPlugin implements Listener {
    private NamespacedKey key;
    private final Map<UUID, Long> ability2Cooldown = new HashMap<>();
    private final Map<UUID, Long> ability3Cooldown = new HashMap<>();
    private final Set<UUID> fallProtection = new HashSet<>();

    @Override
    public void onEnable() {
        key = new NamespacedKey(this, "oblivion_crusher");
        getServer().getPluginManager().registerEvents(this, this);
        getLogger().info("SpiderQuest enabled!");
    }

    private ItemStack createMace() {
        ItemStack mace = new ItemStack(Material.MACE);
        ItemMeta meta = mace.getItemMeta();
        meta.setDisplayName("§5§lOblivion Crusher");
        meta.setLore(Arrays.asList(
            "§7SpiderQuest Legendary Tool",
            "§eLevel: 1",
            "§6Ability 1",
            "§6Ability 2",
            "§6Ability 3"
        ));
        meta.getPersistentDataContainer().set(
            key, PersistentDataType.BYTE, (byte) 1
        );
        mace.setItemMeta(meta);
        return mace;
    }

    private boolean isMace(ItemStack item) {
        if (item == null || item.getType() != Material.MACE
                || !item.hasItemMeta()) return false;
        Byte value = item.getItemMeta().getPersistentDataContainer()
                .get(key, PersistentDataType.BYTE);
        return value != null && value == (byte) 1;
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command,
                             String label, String[] args) {
        if (!(sender instanceof Player player)) {
            sender.sendMessage("Players only.");
            return true;
        }

        if (args.length == 1 && args[0].equalsIgnoreCase("give")) {
            Inventory gui = Bukkit.createInventory(null, 27,
                    "§5SpiderQuest Tools");
            gui.setItem(13, createMace());
            player.openInventory(gui);
        } else {
            player.sendMessage("§cUsage: /tools give");
        }
        return true;
    }

    @EventHandler
    public void onInventoryClick(InventoryClickEvent event) {
        if (!event.getView().getTitle().equals("§5SpiderQuest Tools")) return;
        event.setCancelled(true);

        if (event.getRawSlot() != 13
                || !(event.getWhoClicked() instanceof Player player)) return;

        if (player.getInventory().firstEmpty() == -1) {
            player.sendMessage("§cYour inventory is full!");
        } else {
            player.getInventory().addItem(createMace());
            player.sendMessage("§aYou received §5Oblivion Crusher§a!");
        }
    }

    // Ability 1 and 2: right click
    @EventHandler
    public void onRightClick(PlayerInteractEvent event) {
        Action action = event.getAction();
        if (action != Action.RIGHT_CLICK_AIR
                && action != Action.RIGHT_CLICK_BLOCK) return;

        Player player = event.getPlayer();
        if (!isMace(player.getInventory().getItemInMainHand())) return;

        if (player.isSneaking()) {
            event.setCancelled(true);
            useAbility2(player);
        } else {
            player.setVelocity(player.getVelocity().setY(2.0));
            fallProtection.add(player.getUniqueId());
            player.sendMessage("§d§lWIND BURST!");
        }
    }

    private void useAbility2(Player player) {
        long now = System.currentTimeMillis();
        long ready = ability2Cooldown.getOrDefault(player.getUniqueId(), 0L);

        if (now < ready) {
            player.sendMessage("§cAbility 2 cooldown: "
                    + ((ready - now + 999) / 1000) + "s");
            return;
        }

        ability2Cooldown.put(player.getUniqueId(), now + 180000);
        Location target = player.getEyeLocation()
                .add(player.getEyeLocation().getDirection().multiply(30));

        var result = player.getWorld().rayTraceBlocks(
                player.getEyeLocation(),
                player.getEyeLocation().getDirection(),
                30
        );
        if (result != null && result.getHitPosition() != null) {
            target = result.getHitPosition().toLocation(player.getWorld());
        }

        final Location strikeLocation = target.clone();
        player.sendMessage("§5§lABILITY 2 ACTIVATED!");

        new BukkitRunnable() {
            int count = 0;

            @Override
            public void run() {
                if (count >= 10) {
                    cancel();
                    return;
                }
                strikeLocation.getWorld().strikeLightningEffect(strikeLocation);
                count++;
            }
        }.runTaskTimer(this, 0L, 2L);

        scheduleReady(player, 180000, "ABILITY 2");
    }

    // Ability 3: shift + left click (arm swing)
    @EventHandler
    public void onLeftClick(PlayerAnimationEvent event) {
        Player player = event.getPlayer();
        if (!player.isSneaking()
                || !isMace(player.getInventory().getItemInMainHand())) return;

        useAbility3(player);
    }

    private void useAbility3(Player caster) {
        long now = System.currentTimeMillis();
        long ready = ability3Cooldown.getOrDefault(caster.getUniqueId(), 0L);

        if (now < ready) {
            caster.sendMessage("§cAbility 3 cooldown: "
                    + ((ready - now + 999) / 1000) + "s");
            return;
        }

        ability3Cooldown.put(caster.getUniqueId(), now + 300000);
        caster.sendMessage("§5§lABILITY 3 ACTIVATED!");

        for (Entity entity : caster.getNearbyEntities(5, 5, 5)) {
            if (!(entity instanceof Player target) || target.equals(caster)) continue;

            ItemStack main = target.getInventory().getItemInMainHand();
            ItemStack off = target.getInventory().getItemInOffHand();

            boolean hasTotem =
                    (main != null && main.getType() == Material.TOTEM_OF_UNDYING)
                    || (off != null && off.getType() == Material.TOTEM_OF_UNDYING);

            if (hasTotem) {
                target.damage(1000.0, caster);
                target.sendMessage("§eYour Totem was activated!");
            } else {
                target.damage(10.0, caster);
                target.sendMessage("§cOblivion Crusher hit you!");
            }
        }

        scheduleReady(caster, 300000, "ABILITY 3");
    }

    private void scheduleReady(Player player, long delay, String ability) {
        UUID id = player.getUniqueId();
        Bukkit.getScheduler().runTaskLater(this, () -> {
            Player online = Bukkit.getPlayer(id);
            if (online != null) {
                online.sendTitle("§a" + ability + " READY!", "§7You can use it now",
                        5, 40, 10);
                online.sendMessage("§a" + ability + " READY!");
            }
        }, delay / 50);
    }

    @EventHandler
    public void onFallDamage(EntityDamageEvent event) {
        if (event.getEntity() instanceof Player player
                && event.getCause() == EntityDamageEvent.DamageCause.FALL
                && fallProtection.contains(player.getUniqueId())) {
            event.setCancelled(true);
            fallProtection.remove(player.getUniqueId());
        }
    }
}
'''

path = Path("src/main/java/com/spiderquest/SpiderQuest.java")
path.write_text(code.strip() + "\n", encoding="utf-8")
print("Updated SpiderQuest.java with 3 abilities")
