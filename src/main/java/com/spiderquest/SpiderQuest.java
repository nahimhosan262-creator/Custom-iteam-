package com.spiderquest;

import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.block.Action;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.player.*;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;
import org.bukkit.scheduler.BukkitRunnable;

import java.util.*;

public class SpiderQuest extends JavaPlugin implements Listener {

    private NamespacedKey key;
     private final Set<UUID> windProtection = new HashSet<>();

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

    private String cooldownPath(int ability, UUID id) {
        return "cooldowns.ability" + ability + "." + id;
    }

    private long getCooldown(int ability, UUID id) {
        return getConfig().getLong(cooldownPath(ability, id), 0L);
    }

    private void setCooldown(int ability, UUID id, long readyAt) {
        getConfig().set(cooldownPath(ability, id), readyAt);
        saveConfig();
    }

    private boolean isMace(ItemStack item) {
        if (item == null || item.getType() != Material.MACE
                || !item.hasItemMeta()) return false;

        Byte value = item.getItemMeta()
            .getPersistentDataContainer()
            .get(key, PersistentDataType.BYTE);

        return value != null && value == (byte) 1;
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command,
                             String label, String[] args) {

        if (!sender.hasPermission("spiderquest.admin")) {
            sender.sendMessage("§cYou don't have permission.");
            return true;
        }

        if (!(sender instanceof Player player)) {
            sender.sendMessage("Players only.");
            return true;
        }

        if (args.length == 1 && args[0].equalsIgnoreCase("give")) {
            Inventory gui = Bukkit.createInventory(
                null, 27, "§5SpiderQuest Tools"
            );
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
            return;
        }

        player.getInventory().addItem(createMace());
        player.closeInventory();
        player.sendMessage("§aYou received §5Oblivion Crusher§a!");
    }

    // ABILITY 1: Right Click - Wind Burst
    @EventHandler
    public void onRightClick(PlayerInteractEvent event) {
        if (event.getHand() != EquipmentSlot.HAND) return;

        Action action = event.getAction();

        if (action != Action.RIGHT_CLICK_AIR
                && action != Action.RIGHT_CLICK_BLOCK) return;

        Player player = event.getPlayer();

        if (!isMace(player.getInventory().getItemInMainHand())) return;

        event.setCancelled(true);

        if (player.isSneaking()) {
            useAbility2(player);
            return;
        }

        UUID id = player.getUniqueId();

        windProtection.add(id);
        player.setFallDistance(0);

        Vector velocity = player.getVelocity();
        velocity.setY(2.0);
        player.setVelocity(velocity);

        player.sendMessage("§d§lWIND BURST!");

        new BukkitRunnable() {
            int ticks = 0;

            @Override
            public void run() {
                Player online = Bukkit.getPlayer(id);

                if (online == null || !online.isOnline() || ticks++ >= 1200) {
                    windProtection.remove(id);
                    cancel();
                    return;
                }

                online.setFallDistance(0);

                if (online.isOnGround() && ticks > 5
                        && online.getVelocity().getY() <= 0) {
                    windProtection.remove(id);
                    cancel();
                }
            }
        }.runTaskTimer(this, 2L, 2L);
    }

    @EventHandler
    public void onFallDamage(EntityDamageEvent event) {
        if (!(event.getEntity() instanceof Player player)) return;

        if (event.getCause() == EntityDamageEvent.DamageCause.FALL
                && windProtection.contains(player.getUniqueId())) {
            event.setCancelled(true);
            player.setFallDistance(0);
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent event) {
        windProtection.remove(event.getPlayer().getUniqueId());
    }

    @EventHandler
    public void onDeath(PlayerDeathEvent event) {
        windProtection.remove(event.getEntity().getUniqueId());
    }

    // ABILITY 2: Shift + Right Click - 10 Lightning Strikes
    private void useAbility2(Player player) {
        UUID id = player.getUniqueId();
        long now = System.currentTimeMillis();
        long ready = getCooldown(2, id);

        if (now < ready) {
            player.sendMessage("§cAbility 2 cooldown: "
                + ((ready - now + 999) / 1000) + "s");
            return;
        }

        setCooldown(2, id, now + 180000L);

        Block block = player.getTargetBlockExact(30);
        Location target;

        if (block != null) {
            target = block.getLocation().add(0.5, 1, 0.5);
        } else {
            target = player.getEyeLocation().add(
                player.getEyeLocation().getDirection().multiply(30)
            );
        }

        final Location strike = target.clone();

        player.sendMessage("§5§lABILITY 2 ACTIVATED!");

        new BukkitRunnable() {
            int count = 0;

            @Override
            public void run() {
                if (count >= 10) {
                    cancel();
                    return;
                }

                strike.getWorld().strikeLightning(strike);
                count++;
            }
        }.runTaskTimer(this, 0L, 2L);

        scheduleReady(player, 180000L, "ABILITY 2");
    }

    // ABILITY 3: Shift + Left Click
    @EventHandler
    public void onLeftClick(PlayerAnimationEvent event) {
        Player player = event.getPlayer();

        if (!player.isSneaking()) return;
        if (!isMace(player.getInventory().getItemInMainHand())) return;

        useAbility3(player);
    }

    private void useAbility3(Player caster) {
        UUID id = caster.getUniqueId();
        long now = System.currentTimeMillis();
        long ready = getCooldown(3, id);

        if (now < ready) {
            caster.sendMessage("§cAbility 3 cooldown: "
                + ((ready - now + 999) / 1000) + "s");
            return;
        }

        setCooldown(3, id, now + 300000L);
        caster.sendMessage("§5§lABILITY 3 ACTIVATED!");

        for (Entity entity : caster.getNearbyEntities(5, 5, 5)) {
            if (!(entity instanceof Player target)) continue;
            if (target.equals(caster)) continue;

            if (target.getLocation().distanceSquared(caster.getLocation()) > 25) {
                continue;
            }

            ItemStack main = target.getInventory().getItemInMainHand();
            ItemStack off = target.getInventory().getItemInOffHand();

            boolean hasTotem =
                (main != null && main.getType() == Material.TOTEM_OF_UNDYING)
                || (off != null && off.getType() == Material.TOTEM_OF_UNDYING);

            if (hasTotem) {
                // Lethal damage invokes Minecraft's normal Totem mechanic.
                double lethalDamage =
                    target.getHealth() + target.getAbsorptionAmount() + 100.0;

                target.damage(lethalDamage, caster);
            } else {
                // Exactly 5 hearts of health.
                target.setHealth(Math.max(0.0, target.getHealth() - 10.0));
            }
        }

        scheduleReady(caster, 300000L, "ABILITY 3");
    }

    private void scheduleReady(Player player, long delay, String ability) {
        UUID id = player.getUniqueId();

        Bukkit.getScheduler().runTaskLater(this, () -> {
            Player online = Bukkit.getPlayer(id);

            if (online != null) {
                online.sendTitle(
                    "§a" + ability + " READY!",
                    "§7You can use it now",
                    5, 40, 10
                );
                online.sendMessage("§a" + ability + " READY!");
            }
        }, delay / 50);
    }
}
