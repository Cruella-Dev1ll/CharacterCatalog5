
class Character:
    """Represents a Genshin Impact character."""

    def __init__(
        self,
        id,
        name,
        species="Human",
        role="Unknown",
        description="",
        image_url="",
        vision="Unknown",
        weapon="Unknown",
        nation="Unknown",
        rarity=0,
        constellation="Unknown",
        birthday="Unknown",
        affiliation="Unknown",
        image_card="",
        image_icon="",
        source="local"
    ):
        self.id = str(id)
        self.name = name
        self.species = species
        self.role = role
        self.description = description
        self.image_url = image_url

        self.vision = vision
        self.weapon = weapon
        self.nation = nation
        self.rarity = rarity
        self.constellation = constellation
        self.birthday = birthday
        self.affiliation = affiliation

        self.image_card = image_card or image_url
        self.image_icon = image_icon
        self.source = source

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "species": self.species,
            "role": self.role,
            "description": self.description,
            "image_url": self.image_url,
            "vision": self.vision,
            "weapon": self.weapon,
            "nation": self.nation,
            "rarity": self.rarity,
            "constellation": self.constellation,
            "birthday": self.birthday,
            "affiliation": self.affiliation,
            "image_card": self.image_card,
            "image_icon": self.image_icon,
            "source": self.source
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            name=data["name"],
            species=data.get("species", "Unknown"),
            role=data.get("role", "Unknown"),
            description=data.get("description", ""),
            image_url=data.get("image_url", ""),
            vision=data.get("vision", "Unknown"),
            weapon=data.get("weapon", "Unknown"),
            nation=data.get("nation", "Unknown"),
            rarity=data.get("rarity", 0),
            constellation=data.get("constellation", "Unknown"),
            birthday=data.get("birthday", "Unknown"),
            affiliation=data.get("affiliation", "Unknown"),
            image_card=data.get("image_card", ""),
            image_icon=data.get("image_icon", ""),
            source=data.get("source", "local")
        )
