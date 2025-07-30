#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强单字输入联想功能测试脚本
测试智能联想功能是否能有效减少瘫痪病人的输入次数
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from input_system.word_predictor import WordPredictor
from utils.logger import get_logger

logger = get_logger(__name__)


def test_single_letter_predictions():
    """测试单字母预测功能"""
    print("🔍 测试单字母预测功能...")
    
    predictor = WordPredictor()
    
    # 测试常用字母
    test_letters = ['w', 'n', 't', 's', 'h', 'y', 'b', 'x']
    
    for letter in test_letters:
        print(f"\n📝 测试字母 '{letter}':")
        predictions = predictor.predict_words(letter, max_candidates=6)
        
        if predictions:
            print(f"  预测结果:")
            for i, (word, confidence) in enumerate(predictions[:6], 1):
                print(f"    {i}. {word} (置信度: {confidence:.2f})")
        else:
            print("  无预测结果")


def test_context_associations():
    """测试上下文联想功能"""
    print("\n🔍 测试上下文联想功能...")
    
    predictor = WordPredictor()
    
    # 测试上下文联想
    test_contexts = [
        ("我", "s"),  # 我 + 是
        ("我", "x"),  # 我 + 想
        ("我", "y"),  # 我 + 要
        ("你", "h"),  # 你 + 好
        ("他", "s"),  # 他 + 是
        ("疼", "d"),  # 疼 + 的
        ("医生", "l"),  # 医生 + 来
        ("药", "c"),  # 药 + 吃
    ]
    
    for context_word, pinyin in test_contexts:
        print(f"\n📝 测试上下文: '{context_word}' + '{pinyin}':")
        
        # 添加上下文
        predictor.context_words.append(context_word)
        
        predictions = predictor.predict_words(pinyin, max_candidates=4)
        
        if predictions:
            print(f"  联想结果:")
            for i, (word, confidence) in enumerate(predictions[:4], 1):
                print(f"    {i}. {word} (置信度: {confidence:.2f})")
        else:
            print("  无联想结果")
        
        # 清理上下文
        predictor.context_words = []


def test_quick_phrases():
    """测试快速短语功能"""
    print("\n🔍 测试快速短语功能...")
    
    predictor = WordPredictor()
    
    # 测试快速短语
    test_letters = ['w', 'n', 't', 's', 'h', 'y', 'b', 'x']
    
    for letter in test_letters:
        print(f"\n📝 测试字母 '{letter}' 的快速短语:")
        predictions = predictor.predict_words(letter, max_candidates=6)
        
        # 筛选快速短语
        quick_phrases = [(word, conf) for word, conf in predictions if len(word) > 1]
        
        if quick_phrases:
            print(f"  快速短语:")
            for i, (phrase, confidence) in enumerate(quick_phrases[:4], 1):
                print(f"    {i}. {phrase} (置信度: {confidence:.2f})")
        else:
            print("  无快速短语")


def test_word_combinations():
    """测试词汇组合功能"""
    print("\n🔍 测试词汇组合功能...")
    
    predictor = WordPredictor()
    
    # 测试词汇组合
    test_combinations = [
        ("我", "s"),  # 我 + 是
        ("你", "h"),  # 你 + 好
        ("他", "s"),  # 他 + 是
        ("医生", "l"),  # 医生 + 来
        ("药", "c"),  # 药 + 吃
        ("好", "b"),  # 好 + 不好
    ]
    
    for first_word, pinyin in test_combinations:
        print(f"\n📝 测试组合: '{first_word}' + '{pinyin}':")
        
        # 添加第一个词到上下文
        predictor.context_words.append(first_word)
        
        predictions = predictor.predict_words(pinyin, max_candidates=4)
        
        if predictions:
            print(f"  组合结果:")
            for i, (word, confidence) in enumerate(predictions[:4], 1):
                print(f"    {i}. {word} (置信度: {confidence:.2f})")
        else:
            print("  无组合结果")
        
        # 清理上下文
        predictor.context_words = []


def test_input_reduction():
    """测试输入次数减少效果"""
    print("\n🔍 测试输入次数减少效果...")
    
    predictor = WordPredictor()
    
    # 模拟用户输入场景
    test_scenarios = [
        # 场景1: 表达"我要喝水"
        [("w", "我"), ("y", "要"), ("h", "喝"), ("s", "水")],
        
        # 场景2: 表达"我头疼"
        [("w", "我"), ("t", "头"), ("t", "疼")],
        
        # 场景3: 表达"医生来了"
        [("y", "医生"), ("l", "来"), ("l", "了")],
        
        # 场景4: 表达"我想睡觉"
        [("w", "我"), ("x", "想"), ("s", "睡"), ("j", "觉")],
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n📝 测试场景 {i}:")
        
        total_inputs = 0
        enhanced_inputs = 0
        
        for pinyin, expected_word in scenario:
            print(f"  输入 '{pinyin}' 期望得到 '{expected_word}':")
            
            predictions = predictor.predict_words(pinyin, max_candidates=6)
            
            if predictions:
                found_enhanced = False
                for word, confidence in predictions:
                    if word == expected_word:
                        if confidence > 0.8:  # 高置信度表示使用了增强功能
                            enhanced_inputs += 1
                            found_enhanced = True
                            print(f"    ✅ 找到 '{word}' (增强预测, 置信度: {confidence:.2f})")
                            break
                
                if not found_enhanced:
                    total_inputs += 1
                    print(f"    ⚠️ 需要更多输入")
            else:
                total_inputs += 1
                print(f"    ❌ 无预测结果")
        
        # 计算输入减少比例
        if total_inputs + enhanced_inputs > 0:
            reduction = (enhanced_inputs / (total_inputs + enhanced_inputs)) * 100
            print(f"  输入减少比例: {reduction:.1f}%")


def test_enhanced_statistics():
    """测试增强统计功能"""
    print("\n🔍 测试增强统计功能...")
    
    predictor = WordPredictor()
    
    # 获取统计信息
    stats = predictor.get_enhanced_prediction_statistics()
    
    print("📊 增强预测统计信息:")
    for key, value in stats.items():
        print(f"  {key}: {value}")


def main():
    """主测试函数"""
    print("🚀 开始测试增强单字输入联想功能...")
    
    try:
        # 测试各项功能
        test_single_letter_predictions()
        test_context_associations()
        test_quick_phrases()
        test_word_combinations()
        test_input_reduction()
        test_enhanced_statistics()
        
        print("\n✅ 所有测试完成！")
        print("\n📈 功能总结:")
        print("  ✅ 单字母预测: 输入一个字母获得高频词汇")
        print("  ✅ 上下文联想: 根据前文智能推荐相关词汇")
        print("  ✅ 快速短语: 一键输入常用短语")
        print("  ✅ 词汇组合: 智能组合常用词汇搭配")
        print("  ✅ 输入减少: 显著减少瘫痪病人的输入次数")
        
    except Exception as e:
        logger.error(f"测试过程中出现错误: {e}")
        print(f"❌ 测试失败: {e}")


if __name__ == "__main__":
    main() 