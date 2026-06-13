import tkinter as tk
from tkinter import ttk, messagebox

from models.note import Note
from services import storage_service


class NoteApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Note Taking App")
        self.root.geometry("800x500")

        self.notes = storage_service.load_notes()
        self.selected_note_index = None

        self.build_ui()
        self.refresh_notes()

    def build_ui(self):

        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side="left", fill="y")

        ttk.Label(left_frame, text="Notes").pack(pady=5)

        self.notes_listbox = tk.Listbox(left_frame, width=30)
        self.notes_listbox.pack(fill="y", expand=True)
        self.notes_listbox.bind("<<ListboxSelect>>", self.on_note_select)

        delete_btn = ttk.Button(left_frame, text="Delete Note", command=self.delete_note)
        delete_btn.pack(pady=5)

        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side="left", fill="both", expand=True, padx=10)

        ttk.Label(right_frame, text="Title").pack(anchor="w")

        self.title_entry = ttk.Entry(right_frame)
        self.title_entry.pack(fill="x", pady=5)

        ttk.Label(right_frame, text="Content").pack(anchor="w")

        self.content_text = tk.Text(right_frame, height=15)
        self.content_text.pack(fill="both", expand=True, pady=5)

        button_frame = ttk.Frame(right_frame)
        button_frame.pack(fill="x", pady=5)

        add_btn = ttk.Button(button_frame, text="Add Note", command=self.add_note)
        add_btn.pack(side="left", padx=5)

        update_btn = ttk.Button(button_frame, text="Update Note", command=self.update_note)
        update_btn.pack(side="left", padx=5)

        clear_btn = ttk.Button(button_frame, text="Clear", command=self.clear_fields)
        clear_btn.pack(side="left", padx=5)

    def refresh_notes(self):

        self.notes_listbox.delete(0, tk.END)

        for note in self.notes:
            self.notes_listbox.insert(tk.END, note["title"])

    def add_note(self):

        title = self.title_entry.get().strip()
        content = self.content_text.get("1.0", tk.END).strip()

        if not title:
            messagebox.showwarning("Warning", "Title is required.")
            return

        note = Note(title, content)

        self.notes.append(note.to_dict())

        storage_service.save_notes(self.notes)

        self.refresh_notes()
        self.clear_fields()

    def on_note_select(self, event):

        selection = self.notes_listbox.curselection()

        if not selection:
            return

        index = selection[0]
        note = self.notes[index]

        self.selected_note_index = index

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, note["title"])

        self.content_text.delete("1.0", tk.END)
        self.content_text.insert(tk.END, note["content"])

    def update_note(self):

        if self.selected_note_index is None:
            messagebox.showwarning("Warning", "Select a note first.")
            return

        title = self.title_entry.get().strip()
        content = self.content_text.get("1.0", tk.END).strip()

        if not title:
            messagebox.showwarning("Warning", "Title is required.")
            return

        self.notes[self.selected_note_index]["title"] = title
        self.notes[self.selected_note_index]["content"] = content

        storage_service.save_notes(self.notes)

        self.refresh_notes()

    def delete_note(self):

        selection = self.notes_listbox.curselection()

        if not selection:
            messagebox.showwarning("Warning", "Select a note to delete.")
            return

        index = selection[0]

        confirm = messagebox.askyesno("Confirm", "Delete this note?")

        if confirm:
            del self.notes[index]
            storage_service.save_notes(self.notes)

            self.refresh_notes()
            self.clear_fields()

    def clear_fields(self):

        self.selected_note_index = None

        self.title_entry.delete(0, tk.END)
        self.content_text.delete("1.0", tk.END)

        self.notes_listbox.selection_clear(0, tk.END)
