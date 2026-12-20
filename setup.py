from pathlib import Path

files = {
    "src/main/resources/plugin.yml": """name: SpiderQuest
version: 1.0.0
main: com.spiderquest.SpiderQuest
api-version: '1.21'
commands:
  tools:
    description: Open SpiderQuest tools GUI
    usage: /tools give
""",
}

for filename, content in files.items():
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("Created:", filename)

files = {
    "src/main/java/com/spiderquest/SpiderQuest.java": r'''
package com.spiderquest;

import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.Bukkit;

import java.util.List;

public class SpiderQuest extends JavaPlugin implements Listener {
    private NamespacedKey key;

    @Override
    public void onEnable() {
        key = new NamespacedKey(this, "oblivion_crusher");
        Bukkit.getPluginManager().registerEvents(this, this);
        getLogger().info("SpiderQuest enabled!");
    }

    private ItemStack createMace() {
        ItemStack mace = new ItemStack(Material.MACE);
        ItemMeta meta = mace.getItemMeta();
        meta.setDisplayName("§5§lOblivion Crusher");
        meta.setLore(List.of(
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
            return true;
        }

        player.sendMessage("§cUsage: /tools give");
        return true;
    }

    @EventHandler
    public void onInventoryClick(InventoryClickEvent event) {
        if (!event.getView().getTitle().equals("§5SpiderQuest Tools")) return;

        event.setCancelled(true);
        if (event.getRawSlot() != 13) return;

        if (!(event.getWhoClicked() instanceof Player player)) return;

        ItemStack mace = createMace();
        if (player.getInventory().firstEmpty() == -1) {
            player.sendMessage("§cYour inventory is full!");
        } else {
            player.getInventory().addItem(mace);
            player.sendMessage("§aYou received §5Oblivion Crusher§a!");
        }
    }
}
'''
}

for filename, content in files.items():
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print("Created:", filename)

pom = """<project xmlns="http://maven.apache.org/POM/4.0.0"
xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.spiderquest</groupId>
    <artifactId>SpiderQuest</artifactId>
    <version>1.0.0</version>
    <properties>
        <maven.compiler.release>21</maven.compiler.release>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>
    <repositories>
        <repository>
            <id>papermc</id>
            <url>https://repo.papermc.io/repository/maven-public/</url>
        </repository>
    </repositories>
    <dependencies>
        <dependency>
            <groupId>io.papermc.paper</groupId>
            <artifactId>paper-api</artifactId>
            <version>1.21.4-R0.1-SNAPSHOT</version>
            <scope>provided</scope>
        </dependency>
    </dependencies>
</project>
"""

from pathlib import Path
Path("pom.xml").write_text(pom, encoding="utf-8")
print("Created: pom.xml")
