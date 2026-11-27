import 'dart:convert';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../core/network/api_client.dart';

class ReadingQuestion {
  final String question;
  final List<String> options;
  final int correctIndex;

  const ReadingQuestion(this.question, this.options, this.correctIndex);

  factory ReadingQuestion.fromJson(Map<String, dynamic> json) => ReadingQuestion(
        json['question'] as String,
        (json['options'] as List).cast<String>(),
        json['answer'] as int,
      );
}

class KeyWord {
  final String word;
  final String translation;

  const KeyWord(this.word, this.translation);

  /// "commuting" gibi çekimli biçimleri de yakalamak için kelimenin başıyla karşılaştırır.
  bool matches(String token) {
    final key = word.toLowerCase();
    final stem = key.length > 4 && key.endsWith('e') ? key.substring(0, key.length - 1) : key;
    final lower = token.toLowerCase();
    return lower == key || (lower.startsWith(stem) && lower.length - stem.length <= 4);
  }
}

class ReadingSource {
  final String title;
  final String author;
  final String url;
  final String license;

  const ReadingSource(this.title, this.author, this.url, this.license);
}

class ReadingArticle {
  final String id;
  final String title;
  final String turkishTitle;
  final String level;
  final String category;
  final String content;
  final String turkishSummary;
  final List<KeyWord> keyWords;
  final List<ReadingQuestion> questions;
  final ReadingSource? source; // Boşsa SözEğitim için yazılmış özgün metindir

  const ReadingArticle({
    required this.id,
    required this.title,
    required this.turkishTitle,
    required this.level,
    required this.category,
    required this.content,
    required this.turkishSummary,
    required this.keyWords,
    required this.questions,
    this.source,
  });

  factory ReadingArticle.fromJson(Map<String, dynamic> json) {
    final source = json['source'] as Map<String, dynamic>?;
    return ReadingArticle(
      id: json['id'] as String,
      title: json['title'] as String,
      turkishTitle: json['turkish_title'] as String,
      level: json['level'] as String,
      category: json['category'] as String,
      content: json['content'] as String,
      turkishSummary: json['turkish_summary'] as String,
      keyWords: (json['key_words'] as List)
          .map((k) => KeyWord(k['word'] as String, k['translation'] as String))
          .toList(),
      questions: (json['questions'] as List)
          .map((q) => ReadingQuestion.fromJson(q as Map<String, dynamic>))
          .toList(),
      source: source == null
          ? null
          : ReadingSource(source['title'], source['author'], source['url'], source['license']),
    );
  }

  List<String> get paragraphs => content.split('\n\n');

  int get wordCount => content.split(RegExp(r'\s+')).length;

  int get readingMinutes => (wordCount / 120).ceil().clamp(1, 60);

  KeyWord? keyWordFor(String token) {
    for (final key in keyWords) {
      if (key.matches(token)) return key;
    }
    return null;
  }
}

/// Uygulamayla gelen metinleri hemen, sunucudaki güncel listeyi ise bağlantı varsa sağlar.
class ReadingLibrary {
  ReadingLibrary._();

  static const _readKey = 'read_articles';

  static List<ReadingArticle> _parse(List<dynamic> raw) =>
      raw.map((item) => ReadingArticle.fromJson(item as Map<String, dynamic>)).toList();

  static Future<List<ReadingArticle>> loadBundled() async =>
      _parse(json.decode(await rootBundle.loadString('assets/reading_articles.json', cache: false)) as List<dynamic>);

  /// Sunucuya ulaşılamazsa null döner.
  static Future<List<ReadingArticle>?> loadRemote(ApiClient apiClient) async {
    try {
      return _parse(await apiClient.get('/api/reading/') as List<dynamic>);
    } catch (_) {
      return null;
    }
  }

  static Future<Set<String>> readIds() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      return (prefs.getStringList(_readKey) ?? []).toSet();
    } catch (_) {
      return {};
    }
  }

  static Future<void> markRead(String id) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final ids = (prefs.getStringList(_readKey) ?? []).toSet()..add(id);
      await prefs.setStringList(_readKey, ids.toList());
    } catch (_) {}
  }
}
