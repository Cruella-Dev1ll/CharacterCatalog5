import tkinter as tk
import time
from tkinter import ttk, messagebox
from pathlib import Path
from PIL import Image, ImageTk
from core.repository import JsonCharacterRepository
from core.image_cache import CharacterImageCache
from core.paths import get_data_path

class CharacterCatalogGUI:
    """Graphical interface for the character catalog."""

    def __init__(self, root):
        self.root = root

        startup_start = time.perf_counter()

        def checkpoint(name):
            elapsed = time.perf_counter() - startup_start
            print(f"[STARTUP] {name}: {elapsed:.3f} sec")

        self.root.title("Genshin Impact Character Catalog")
        self.root.geometry("1100x750")
        self.root.minsize(750, 500)

        self.repository = JsonCharacterRepository(
            get_data_path("characters.json")
        )
        checkpoint("Repository initialization")

        self.image_cache = CharacterImageCache()
        checkpoint("Image cache initialization")

        self.characters = []
        self.image_references = []

        self._render_queue = []
        self._render_index = 0
        self._render_after_id = None

        self.photo_cache = {}
        self.search_after_id = None

        self.search_var = tk.StringVar()

        self._configure_style()
        checkpoint("Style")

        self._create_header()
        checkpoint("Header")

        self._create_search()
        checkpoint("Search")

        self._create_scrollable_area()
        checkpoint("Scrollable area")

        self._load_characters()
        checkpoint("Character loading")

        self.search_var.trace_add(
            "write",
            self._on_search
        )
        checkpoint("GUI initialization complete")

    def _configure_style(self):
        style = ttk.Style()

        style.configure(
            "Title.TLabel",
            font=("Arial", 20, "bold")
        )
        style.configure(
            "CharacterName.TLabel",
            font=("Arial", 12, "bold")
        )
        style.configure(
            "Info.TLabel",
            font=("Arial", 10)
        )
        style.configure(
            "Card.TFrame",
            relief="solid",
            borderwidth=1
        )

    def _create_header(self):
        header = ttk.Frame(self.root, padding=15)
        header.pack(fill="x")

        title = ttk.Label(
            header,
            text="GENSHIN IMPACT CHARACTER CATALOG",
            style="Title.TLabel"
        )
        title.pack(side="left")
        refresh_button = ttk.Button(
            header,
            text="Reload Catalog",
            command=self._load_characters
        )
        refresh_button.pack(side="right")

    def _create_search(self):
        search_frame = ttk.Frame(
            self.root,
            padding=(15, 0, 15, 15)
        )
        search_frame.pack(fill="x")
        ttk.Label(
            search_frame,
            text="Search characters:"
        ).pack(side="left", padx=(0, 10))

        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var
        )
        search_entry.pack(
            side="left",
            fill="x",
            expand=True
        )

    def _create_scrollable_area(self):
        container = ttk.Frame(self.root)
        container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.canvas = tk.Canvas(
            container,
            highlightthickness=0,
            borderwidth=0,
            background="#f0f0f0"
        )
        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )

        self.cards_frame = tk.Frame(
            self.canvas,
            bg="#f0f0f0"
        )
        self.cards_window = self.canvas.create_window(
            (0, 0),
            window=self.cards_frame,
            anchor="nw"
        )

        self.cards_frame.bind(
            "<Configure>",
            self._update_scroll_region
        )
        self.canvas.bind(
            "<Configure>",
            self._resize_cards_area
        )
        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )
        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )
        scrollbar.pack(
            side="right",
            fill="y"
        )
        self.canvas.bind_all(
            "<MouseWheel>",
            self._on_mousewheel
        )

    def _update_scroll_region(self, event=None):
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def _resize_cards_area(self, event):
        self.canvas.itemconfigure(
            self.cards_window,
            width=event.width
        )

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(
            -1 * (event.delta // 120),
            "units"
        )

    def _load_characters(self):
        try:
            self.characters = self.repository.get_all()
            self._display_characters(self.characters)

        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Catalog Error",
                f"Could not load characters:\n{error}"
            )

    def _on_search(self, *args):
        """Debounced character search."""

        if self.search_after_id is not None:
            self.root.after_cancel(self.search_after_id)

        self.search_after_id = self.root.after(
            180,
            self._perform_search
        )

    def _perform_search(self):
        """Filter characters after the user stops typing."""

        self.search_after_id = None
        query = self.search_var.get().strip().lower()

        if not query:
            self._display_characters(self.characters)
            return

        filtered = [
            character
            for character in self.characters
            if query in str(character.name).lower()
               or query in str(character.nation).lower()
               or query in str(character.vision).lower()
               or query in str(character.weapon).lower()
        ]

        self._display_characters(filtered)

    def _get_character_image(self, character):
        image_urls = [
            getattr(character, "image_card", None),
            getattr(character, "image_url", None),
            getattr(character, "image_icon", None)
        ]

        for image_url in image_urls:
            if not image_url:
                continue
            local_path = self.image_cache.get_local_path(
                image_url
            )
            if local_path:
                return Path(local_path)
        return None

    def _display_characters(self, characters):
        """Prepare character cards for progressive rendering."""

        # Cancel previous rendering if it is still running.
        if self._render_after_id is not None:
            self.root.after_cancel(self._render_after_id)
            self._render_after_id = None

        # Remove old cards.
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        self.image_references.clear()

        columns = 3

        for column in range(columns):
            self.cards_frame.columnconfigure(
                column,
                weight=1
            )

        self._render_queue = list(characters)
        self._render_index = 0

        if not self._render_queue:
            ttk.Label(
                self.cards_frame,
                text="No characters found.",
                font=("Arial", 13)
            ).grid(
                row=0,
                column=0,
                columnspan=columns,
                pady=30
            )
            return

        # Start rendering after the GUI event loop begins.
        self._render_after_id = self.root.after(
            0,
            self._render_next_batch
        )

    def _render_next_batch(self):
        """Render a small batch of cards without blocking the GUI."""

        self._render_after_id = None

        batch_size = 12
        columns = 3

        end_index = min(
            self._render_index + batch_size,
            len(self._render_queue)
        )

        for index in range(self._render_index, end_index):
            character = self._render_queue[index]

            row = index // columns
            column = index % columns

            self._create_character_card(
                character,
                row,
                column
            )

        self._render_index = end_index

        if self._render_index < len(self._render_queue):
            self._render_after_id = self.root.after(
                1,
                self._render_next_batch
            )

    def _display_character_image(self, card, character):
        """Display a cached character portrait."""

        image_box = tk.Frame(
            card,
            width=180,
            height=210,
            bg="#eeeeee"
        )

        image_box.pack(pady=(0, 8))
        image_box.pack_propagate(False)

        image_path = self._get_character_image(character)

        if not image_path:
            tk.Label(
                image_box,
                text="Image not cached",
                bg="#eeeeee",
                fg="#555555"
            ).place(relx=0.5, rely=0.5, anchor="center")
            return

        try:
            image_path = str(image_path.resolve())

            photo = self.photo_cache.get(image_path)

            if photo is None:
                with Image.open(image_path) as source:
                    image = source.convert("RGBA")
                    image.thumbnail(
                        (160, 190),
                        Image.Resampling.LANCZOS
                    )

                    background = Image.new(
                        "RGBA",
                        (180, 210),
                        "#eeeeee"
                    )

                    x = (180 - image.width) // 2
                    y = (210 - image.height) // 2

                    background.alpha_composite(image, (x, y))

                photo = ImageTk.PhotoImage(background)

                self.photo_cache[image_path] = photo

            image_label = tk.Label(
                image_box,
                image=photo,
                bg="#eeeeee"
            )

            image_label.image = photo
            image_label.pack(fill="both", expand=True)

        except (OSError, ValueError, tk.TclError) as error:
            tk.Label(
                image_box,
                text="Image unavailable",
                bg="#eeeeee",
                fg="#555555"
            ).place(relx=0.5, rely=0.5, anchor="center")

            print(f"Could not display character image: {error}")

    def _create_character_card(self, character, row, column):
        card = tk.Frame(
            self.cards_frame,
            bg="white",
            highlightbackground="#cccccc",
            highlightthickness=1,
            padx=10,
            pady=10
        )

        card.grid(
            row=row,
            column=column,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        self._display_character_image(card, character)

        tk.Label(
            card,
            text=character.name,
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#222222"
        ).pack(anchor="center", pady=(0, 8))

        information = [
            f"Vision: {getattr(character, 'vision', 'Unknown')}",
            f"Weapon: {getattr(character, 'weapon', 'Unknown')}",
            f"Nation: {getattr(character, 'nation', 'Unknown')}",
            f"Rarity: {getattr(character, 'rarity', 'Unknown')}★"
        ]

        for item in information:
            tk.Label(
                card,
                text=item,
                font=("Arial", 10),
                bg="white",
                fg="#333333",
                anchor="w"
            ).pack(anchor="w")

        tk.Button(
            card,
            text="View Details",
            command=lambda c=character: self._show_details(c),
            cursor="hand2"
        ).pack(
            fill="x",
            pady=(10, 0)
        )

    def _show_details(self, character):
        """Open a styled window with detailed character information."""

        window = tk.Toplevel(self.root)
        window.title(f"{character.name} - Character Profile")
        window.geometry("720x720")
        window.minsize(650, 650)
        window.configure(bg="#17212b")
        window.transient(self.root)

        # Main container
        main_frame = tk.Frame(
            window,
            bg="#17212b",
            padx=22,
            pady=22
        )
        main_frame.pack(fill="both", expand=True)

        # Header
        header = tk.Frame(
            main_frame,
            bg="#253747",
            padx=18,
            pady=14
        )
        header.pack(fill="x", pady=(0, 18))

        tk.Label(
            header,
            text=str(character.name).upper(),
            font=("Arial", 22, "bold"),
            fg="#ffffff",
            bg="#253747"
        ).pack(side="left")

        vision = str(getattr(character, "vision", "Unknown"))

        element_colors = {
            "Anemo": "#73c9a5",
            "Cryo": "#91d9ed",
            "Dendro": "#a6c96b",
            "Electro": "#bd9be8",
            "Geo": "#e6bd65",
            "Hydro": "#69aee8",
            "Pyro": "#e98565"
        }

        tk.Label(
            header,
            text=vision.upper(),
            font=("Arial", 11, "bold"),
            fg=element_colors.get(vision, "#ffffff"),
            bg="#253747"
        ).pack(side="right", padx=5)

        # Character content
        # Important: this block does not expand vertically.
        content = tk.Frame(
            main_frame,
            bg="#17212b"
        )
        content.pack(fill="x", expand=False)

        # Character portrait
        portrait_frame = tk.Frame(
            content,
            bg="#253747",
            width=230,
            height=340
        )
        portrait_frame.pack(
            side="left",
            padx=(0, 20)
        )
        portrait_frame.pack_propagate(False)

        image_path = self._get_character_image(character)

        if image_path:
            try:
                with Image.open(image_path) as source:
                    image = source.convert("RGBA")
                    image.thumbnail(
                        (210, 310),
                        Image.Resampling.LANCZOS
                    )

                    background = Image.new(
                        "RGBA",
                        (230, 340),
                        "#253747"
                    )

                    x = (230 - image.width) // 2
                    y = (340 - image.height) // 2

                    background.alpha_composite(
                        image,
                        (x, y)
                    )

                photo = ImageTk.PhotoImage(background)

                image_label = tk.Label(
                    portrait_frame,
                    image=photo,
                    bg="#253747"
                )
                image_label.image = photo
                image_label.pack(expand=True)

            except (OSError, ValueError, tk.TclError) as error:
                print(f"Could not display character portrait: {error}")

                tk.Label(
                    portrait_frame,
                    text="Image unavailable",
                    fg="#cbd5df",
                    bg="#253747",
                    font=("Arial", 11)
                ).pack(expand=True)

        else:
            tk.Label(
                portrait_frame,
                text="Image not cached",
                fg="#cbd5df",
                bg="#253747",
                font=("Arial", 11)
            ).pack(expand=True)

        # Information panel
        info_frame = tk.Frame(
            content,
            bg="#17212b"
        )
        info_frame.pack(
            side="left",
            fill="both",
            expand=True
        )

        tk.Label(
            info_frame,
            text="CHARACTER INFORMATION",
            font=("Arial", 12, "bold"),
            fg="#e5c58b",
            bg="#17212b"
        ).pack(
            anchor="w",
            pady=(0, 12)
        )

        fields = [
            ("ID", getattr(character, "id", "Unknown")),
            ("Vision", vision),
            ("Weapon", getattr(character, "weapon", "Unknown")),
            ("Nation", getattr(character, "nation", "Unknown")),
            ("Rarity", f"{getattr(character, 'rarity', 'Unknown')} ★"),
            ("Constellation", getattr(character, "constellation", "Unknown")),
            ("Birthday", getattr(character, "birthday", "Unknown")),
            ("Affiliation", getattr(character, "affiliation", "Unknown"))
        ]

        for label, value in fields:
            row = tk.Frame(
                info_frame,
                bg="#253747",
                padx=10,
                pady=7
            )
            row.pack(
                fill="x",
                pady=3
            )

            tk.Label(
                row,
                text=label,
                font=("Arial", 9),
                fg="#9eafbd",
                bg="#253747",
                width=14,
                anchor="w"
            ).pack(side="left")

            tk.Label(
                row,
                text=str(value),
                font=("Arial", 10, "bold"),
                fg="#ffffff",
                bg="#253747",
                anchor="w",
                wraplength=190,
                justify="left"
            ).pack(
                side="left",
                fill="x",
                expand=True
            )

        # Description section
        # This block receives all remaining vertical space.
        description_frame = tk.Frame(
            main_frame,
            bg="#253747",
            padx=14,
            pady=12
        )
        description_frame.pack(
            fill="both",
            expand=True,
            pady=(18, 12)
        )

        tk.Label(
            description_frame,
            text="DESCRIPTION",
            font=("Arial", 10, "bold"),
            fg="#e5c58b",
            bg="#253747"
        ).pack(
            anchor="w",
            pady=(0, 8)
        )

        # Scrollable description
        description_container = tk.Frame(
            description_frame,
            bg="#253747"
        )
        description_container.pack(
            fill="both",
            expand=True
        )

        description_scrollbar = ttk.Scrollbar(
            description_container,
            orient="vertical"
        )
        description_scrollbar.pack(
            side="right",
            fill="y"
        )

        description_text = tk.Text(
            description_container,
            wrap="word",
            font=("Arial", 10),
            fg="#e0e6ed",
            bg="#253747",
            relief="flat",
            borderwidth=0,
            height=5,
            padx=5,
            pady=5,
            yscrollcommand=description_scrollbar.set,
            state="normal"
        )
        description_text.pack(
            side="left",
            fill="both",
            expand=True
        )

        description_scrollbar.config(
            command=description_text.yview
        )

        description = getattr(
            character,
            "description",
            None
        )

        if not description:
            description = "No description available."

        description_text.insert(
            "1.0",
            str(description)
        )

        description_text.config(
            state="disabled"
        )

        # Close button
        close_button = tk.Button(
            main_frame,
            text="CLOSE",
            font=("Arial", 10, "bold"),
            fg="#ffffff",
            bg="#536b80",
            activebackground="#718ba1",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            command=window.destroy,
            padx=25,
            pady=8
        )
        close_button.pack(anchor="e")

def main():
    root = tk.Tk()
    app = CharacterCatalogGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
