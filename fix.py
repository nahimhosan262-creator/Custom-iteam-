from pathlib import Path

p = Path("src/main/java/com/spiderquest/SpiderQuest.java")
s = p.read_text(encoding="utf-8")

s = s.replace(
'''        if (!isMace(player.getInventory().getItemInMainHand())) return;

        if (player.isSneaking()) {
            event.setCancelled(true);
            useAbility2(player);
        } else {
            player.setVelocity(player.getVelocity().setY(2.0));
            fallProtection.add(player.getUniqueId());
            player.sendMessage("§d§lWIND BURST!");
        }''',
'''        if (!isMace(player.getInventory().getItemInMainHand())) return;

        event.setCancelled(true);

        if (player.isSneaking()) {
            useAbility2(player);
        } else {
            player.setFallDistance(0);
            player.setVelocity(player.getVelocity().setY(2.0));
            UUID id = player.getUniqueId();
            fallProtection.add(id);
            player.sendMessage("§d§lWIND BURST!");

            Bukkit.getScheduler().runTaskLater(this, () -> {
                fallProtection.remove(id);
            }, 1200L);
        }'''
)

s = s.replace(
'''            if (hasTotem) {
                target.damage(1000.0, caster);
                target.sendMessage("§eYour Totem was activated!");
            } else {
                target.damage(10.0, caster);
                target.sendMessage("§cOblivion Crusher hit you!");
            }''',
'''            if (hasTotem) {
                // Lethal damage triggers the actual Minecraft Totem mechanic.
                target.damage(
                    target.getHealth() + target.getAbsorptionAmount() + 100.0,
                    caster
                );
                target.sendMessage("§eYour Totem was activated!");
            } else {
                // Remove exactly 5 hearts, ignoring armor reduction.
                double newHealth = Math.max(0.0, target.getHealth() - 10.0);
                target.setHealth(newHealth);
                target.sendMessage("§cOblivion Crusher hit you!");
            }'''
)

s = s.replace(
'''            event.setCancelled(true);
            fallProtection.remove(player.getUniqueId());''',
'''            event.setCancelled(true);
            player.setFallDistance(0);
            fallProtection.remove(player.getUniqueId());'''
)

p.write_text(s, encoding="utf-8")
print("Applied ability fixes.")
