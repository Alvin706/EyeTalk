#!/usr/bin/env python3
"""
词库覆盖测试脚本
检查仅保留一个词库是否能保证功能完整
"""

import json

def test_dictionary_coverage():
    """测试词库覆盖情况"""
    print("=== 词库覆盖完整性测试 ===")
    
    # 加载词库
    with open('data/pinyin_dict.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"词库统计:")
    print(f"  总拼音数: {len(data)}")
    print(f"  总词汇数: {sum(len(words) for words in data.values())}")
    
    # 重要词汇检查
    important_words = [
        '我', '你', '他', '她', '它', '我们', '你们', '他们',
        '是', '不是', '有', '没有', '好', '不好', '可以', '不可以',
        '吃', '喝', '睡', '醒', '疼', '痒', '冷', '热', '饿', '渴',
        '医生', '护士', '药', '打针', '输液', '检查', '治疗', '康复',
        '帮助', '救命', '紧急', '危险', '小心', '快', '慢', '停',
        '高兴', '开心', '难过', '伤心', '痛苦', '害怕', '紧张',
        '头', '脸', '眼睛', '手', '腿', '脚', '心脏', '肺',
        '现在', '今天', '明天', '昨天', '上午', '下午', '晚上',
        '一', '二', '三', '十', '百', '千', '万'
    ]
    
    found_words = []
    missing_words = []
    
    for word in important_words:
        found = False
        for pinyin, words in data.items():
            if word in words:
                found_words.append(word)
                found = True
                break
        if not found:
            missing_words.append(word)
    
    print(f"\n重要词汇检查:")
    print(f"  找到: {len(found_words)} 个")
    print(f"  缺失: {len(missing_words)} 个")
    print(f"  覆盖率: {len(found_words)}/{len(important_words)} = {len(found_words)/len(important_words)*100:.1f}%")
    
    if missing_words:
        print(f"  缺失的重要词汇: {missing_words}")
    else:
        print("  ✅ 所有重要词汇都已覆盖")
    
    # 功能测试
    print(f"\n功能测试:")
    
    # 测试单字母预测
    try:
        with open('data/single_letter_predictions.json', 'r', encoding='utf-8') as f:
            single_letter_data = json.load(f)
        
        single_letter_test = ['c', 'h', 't', 'y', 'w']
        print("  单字母预测:")
        for letter in single_letter_test:
            if letter in single_letter_data:
                words = single_letter_data[letter][:3] if len(single_letter_data[letter]) >= 3 else single_letter_data[letter]
                print(f"    {letter}: {words}")
            else:
                print(f"    {letter}: 无预测")
    except:
        print("  单字母预测: 词典文件不存在")
    
    # 测试完整拼音
    pinyin_test = ['chi', 'yi', 'hao', 'wo', 'ni', 'ta']
    print("  完整拼音:")
    for pinyin in pinyin_test:
        if pinyin in data:
            words = data[pinyin][:3] if len(data[pinyin]) >= 3 else data[pinyin]
            print(f"    {pinyin}: {words}")
        else:
            print(f"    {pinyin}: 无匹配")
    
    # 评估结果
    coverage_rate = len(found_words) / len(important_words)
    if coverage_rate >= 0.95:
        print(f"\n✅ 词库覆盖完整，功能可以保证")
    elif coverage_rate >= 0.8:
        print(f"\n⚠️  词库覆盖较好，基本功能可以保证")
    else:
        print(f"\n❌ 词库覆盖不足，可能影响功能完整性")

if __name__ == "__main__":
    test_dictionary_coverage() 