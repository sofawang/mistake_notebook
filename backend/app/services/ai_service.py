from openai import OpenAI
from typing import Optional, Dict, Any
import json
import logging
import time
from app.config import settings

# 获取AI专用日志记录器
ai_logger = logging.getLogger("ai")
logger = logging.getLogger(__name__)


class AIService:
    """AI服务 - 使用OpenAI兼容模式支持智谱GLM等模型"""

    def __init__(self):
        self.client = OpenAI(
            api_key=settings.AI_API_KEY,
            base_url=settings.AI_BASE_URL
        )
        self.model = settings.AI_MODEL
        logger.info(f"AI服务初始化完成 - 模型: {self.model}, Base URL: {settings.AI_BASE_URL}")

    def ocr_image(self, image_path: str) -> Optional[str]:
        """
        使用智谱GLM-4V视觉模型识别图片中的文字
        """
        start_time = time.time()
        ai_logger.info(f"开始OCR识别 - 图片路径: {image_path}")

        try:
            import base64

            # 读取图片并转换为base64
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')

            image_size = len(image_data)
            ai_logger.info(f"图片读取成功 - 大小: {image_size} bytes")

            # 使用视觉模型进行OCR
            response = self.client.chat.completions.create(
                model="glm-4v",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "图片为拍摄的作业题目图片，拍照时可能会摄入相邻题目，请针对性识别图片中完整的题目及作题过程与答案，忽略相邻题目，直接输出文字。对于数学公式，请使用LaTeX格式，用$包裹行内公式，用$$包裹块级公式。例如：$x^2 + y^2 = r^2$"
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_data}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.1
            )

            result = response.choices[0].message.content
            elapsed_time = time.time() - start_time

            ai_logger.info(
                f"OCR识别成功 - 耗时: {elapsed_time:.2f}s, "
                f"识别文字长度: {len(result) if result else 0}"
            )

            return result

        except Exception as e:
            elapsed_time = time.time() - start_time
            ai_logger.error(
                f"OCR识别失败 - 图片: {image_path}, "
                f"耗时: {elapsed_time:.2f}s, 错误: {str(e)}",
                exc_info=True
            )
            return None

    def ocr_image_split(self, image_path: str) -> Optional[Dict[str, str]]:
        """
        使用智谱GLM-4V视觉模型识别题目图片，将内容分为原题和原解答两部分。
        用于上传原始错题图片时调用。
        Returns: {'question': 原题内容, 'original_answer': 学生原始解答}
        """
        start_time = time.time()
        ai_logger.info(f"开始分离式OCR识别 - 图片路径: {image_path}")

        try:
            import base64

            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')

            ai_logger.info(f"图片读取成功 - 大小: {len(image_data)} bytes")

            response = self.client.chat.completions.create(
                model="glm-4v",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": (
                                    "图片为拍摄的作业题目图片，可能同时包含印刷题目和学生手写解答，"
                                    "拍照时可能会摄入相邻题目请忽略。"
                                    "请分别识别并以JSON格式返回，数学公式使用LaTeX格式（行内用$，块级用$$）：\n"
                                    "{\n"
                                    '  "question": "题目原文（仅印刷题目部分，不含学生解答）",\n'
                                    '  "original_answer": "学生的手写解题过程和答案（若图片中有则提取，否则为空字符串）"\n'
                                    "}\n"
                                    "只输出JSON，不要添加任何解释或markdown代码块。"
                                )
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_data}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.1
            )

            raw = (response.choices[0].message.content or "").strip()
            elapsed_time = time.time() - start_time

            # 去除可能的 markdown 代码块包裹
            if raw.startswith("```"):
                lines = raw.splitlines()
                raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

            parsed = json.loads(raw)
            question = parsed.get("question", "").strip()
            original_answer = parsed.get("original_answer", "").strip()

            ai_logger.info(
                f"分离式OCR识别成功 - 耗时: {elapsed_time:.2f}s, "
                f"原题长度: {len(question)}, 原解答长度: {len(original_answer)}"
            )

            return {"question": question, "original_answer": original_answer}

        except Exception as e:
            elapsed_time = time.time() - start_time
            ai_logger.error(
                f"分离式OCR识别失败 - 图片: {image_path}, "
                f"耗时: {elapsed_time:.2f}s, 错误: {str(e)}",
                exc_info=True
            )
            return None

    def analyze_mistake(
        self,
        question_content: str,
        user_answer: str,
        subject: str,
        image_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        使用AI分析错题。
        当提供 image_path 时，将原题图片与OCR修订文字一起送入视觉模型进行分析。
        返回: {
            'correct_answer': str,
            'analysis': str,
            'knowledge_points': List[str],
            'chapter': str,
            'question_type': str
        }
        """
        start_time = time.time()
        ai_logger.info(
            f"开始分析错题 - 科目: {subject}, 题目长度: {len(question_content)}, "
            f"携带图片: {'是' if image_path else '否'}"
        )

        json_format = (
            "请以JSON格式返回，格式如下：\n"
            "{\n"
            '    "correct_answer": "正确答案（数学公式用LaTeX格式）",\n'
            '    "analysis": "详细的错因分析（数学公式用LaTeX格式）",\n'
            '    "knowledge_points": ["知识点1", "知识点2"],\n'
            '    "chapter": "章节名称",\n'
            '    "question_type": "题型"\n'
            "}"
        )

        latex_note = (
            "重要：对于数学公式，请使用LaTeX格式，用$包裹行内公式，用$$包裹块级公式。\n"
            "例如：行内公式 $x^2 + y^2 = r^2$，块级公式 $$\\int_0^1 x^2 dx = \\frac{1}{3}$$\n\n"
        )

        try:
            # 构建文字分析 prompt（始终需要，视觉模型失败时作为降级）
            if user_answer:
                text_prompt = (
                    f"请分析以下错题：\n\n"
                    f"科目：{subject}\n"
                    f"题目内容：{question_content}\n"
                    f"学生答案：{user_answer}\n\n"
                    f"请提供以下分析：\n"
                    f"1. 正确答案\n"
                    f"2. 错因分析（为什么做错，是计算错误、概念不清还是其他原因）\n"
                    f"3. 涉及的知识点（列表形式）\n"
                    f"4. 所属章节\n"
                    f"5. 题型分类\n\n"
                    f"{latex_note}"
                    f"{json_format}"
                )
            else:
                text_prompt = (
                    f"请解答并分析以下题目：\n\n"
                    f"科目：{subject}\n"
                    f"题目内容：{question_content}\n\n"
                    f"请提供以下分析：\n"
                    f"1. 正确答案\n"
                    f"2. 解题思路与要点分析\n"
                    f"3. 涉及的知识点（列表形式）\n"
                    f"4. 所属章节\n"
                    f"5. 题型分类\n\n"
                    f"{latex_note}"
                    f"{json_format}"
                )

            raw_response = None

            if image_path:
                # 尝试图文结合分析：视觉模型仅用于辅助，文字内容优先
                try:
                    import base64
                    with open(image_path, 'rb') as f:
                        image_data = base64.b64encode(f.read()).decode('utf-8')

                    vision_prompt = (
                        f"图片为原始错题图片，仅作辅助参考。\n\n"
                        + text_prompt
                    )

                    vis_response = self.client.chat.completions.create(
                        model="glm-4v",
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": vision_prompt},
                                    {
                                        "type": "image_url",
                                        "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}
                                    }
                                ]
                            }
                        ],
                        temperature=0.7
                    )
                    raw_response = vis_response.choices[0].message.content
                    ai_logger.debug(f"视觉模型原始响应: {raw_response!r}")

                    # glm-4v 对复杂分析 prompt 可能返回特殊 token（如 <|observation|>）
                    # 或空响应，此时降级到文字模型
                    if (not raw_response
                            or not raw_response.strip()
                            or raw_response.strip().startswith("<|")):
                        ai_logger.warning(
                            f"视觉模型返回无效响应（{raw_response!r:.50}），降级到文字模型"
                        )
                        raw_response = None

                except Exception as vis_err:
                    ai_logger.warning(f"视觉模型调用失败，降级到文字模型: {vis_err}")
                    raw_response = None

            # 视觉模型未产生有效响应时，使用文字模型（带一次重试）
            if not raw_response:
                ai_logger.info("使用文字模型进行错题分析")
                try:
                    raw_response = self._chat(text_prompt)
                except Exception as chat_err:
                    ai_logger.warning(f"文字模型首次调用失败，重试一次: {chat_err}")
                    raw_response = self._chat(text_prompt)

            # 从响应中提取 JSON（兼容 markdown 代码块及前后说明文字）
            import re
            cleaned = (raw_response or "").strip()
            # 优先尝试提取 ```json ... ``` 或 ``` ... ``` 代码块中的内容
            code_block = re.search(r"```(?:json)?\s*([\s\S]+?)```", cleaned)
            if code_block:
                cleaned = code_block.group(1).strip()
            # 若无代码块，尝试直接提取第一个 {...} 结构
            elif not cleaned.startswith("{"):
                json_match = re.search(r"\{[\s\S]+\}", cleaned)
                if json_match:
                    cleaned = json_match.group(0)

            result = json.loads(cleaned)
            elapsed_time = time.time() - start_time

            ai_logger.info(
                f"错题分析成功 - 科目: {subject}, "
                f"知识点数: {len(result.get('knowledge_points', []))}, "
                f"耗时: {elapsed_time:.2f}s"
            )

            return result

        except Exception as e:
            elapsed_time = time.time() - start_time
            ai_logger.error(
                f"错题分析失败 - 科目: {subject}, "
                f"耗时: {elapsed_time:.2f}s, 错误: {str(e)}",
                exc_info=True
            )
            return {
                'correct_answer': '',
                'analysis': '',
                'knowledge_points': [],
                'chapter': '',
                'question_type': ''
            }

    def generate_similar_questions(self, question_content: str, subject: str, count: int = 3) -> list:
        """
        生成相似题目
        """
        start_time = time.time()
        ai_logger.info(f"开始生成练习题 - 科目: {subject}, 数量: {count}")

        prompt = f"""请根据以下题目生成{count}道类似的练习题：

科目：{subject}
原题：{question_content}

要求：
1. 题目类型和难度相似
2. 考查相同的知识点
3. 每道题都要提供正确答案
4. 对于数学公式，请使用LaTeX格式，用$包裹行内公式，用$$包裹块级公式

请以JSON格式返回，格式如下：
[
    {{
        "question": "题目内容（数学公式用LaTeX格式）",
        "answer": "正确答案（数学公式用LaTeX格式）"
    }},
    ...
]
"""
        try:
            response = self._chat(prompt)
            questions = json.loads(response)
            elapsed_time = time.time() - start_time

            ai_logger.info(
                f"练习题生成成功 - 科目: {subject}, "
                f"生成数量: {len(questions)}, 耗时: {elapsed_time:.2f}s"
            )

            return questions

        except Exception as e:
            elapsed_time = time.time() - start_time
            ai_logger.error(
                f"练习题生成失败 - 科目: {subject}, "
                f"耗时: {elapsed_time:.2f}s, 错误: {str(e)}",
                exc_info=True
            )
            return []

    def check_answer(self, question: str, user_answer: str, correct_answer: str) -> bool:
        """
        使用AI判断答案是否正确
        """
        start_time = time.time()
        ai_logger.info(f"开始判断答案 - 题目长度: {len(question)}")

        prompt = f"""请判断学生的答案是否正确：

题目：{question}
正确答案：{correct_answer}
学生答案：{user_answer}

请只回答"正确"或"错误"。
"""
        try:
            response = self._chat(prompt)
            is_correct = "正确" in response
            elapsed_time = time.time() - start_time

            ai_logger.info(
                f"答案判断完成 - 结果: {'正确' if is_correct else '错误'}, "
                f"耗时: {elapsed_time:.2f}s"
            )

            return is_correct

        except Exception as e:
            elapsed_time = time.time() - start_time
            ai_logger.error(
                f"答案判断失败 - 耗时: {elapsed_time:.2f}s, 错误: {str(e)}",
                exc_info=True
            )
            return False

    def _chat(self, prompt: str) -> str:
        """
        调用AI聊天API (OpenAI兼容模式)
        """
        start_time = time.time()
        prompt_length = len(prompt)

        try:
            ai_logger.debug(f"调用AI API - 模型: {self.model}, Prompt长度: {prompt_length}")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7
            )

            result = response.choices[0].message.content
            elapsed_time = time.time() - start_time

            ai_logger.debug(
                f"AI API调用成功 - 模型: {self.model}, "
                f"响应长度: {len(result)}, 耗时: {elapsed_time:.2f}s"
            )

            return result

        except Exception as e:
            elapsed_time = time.time() - start_time
            ai_logger.error(
                f"AI API调用失败 - 模型: {self.model}, "
                f"Prompt长度: {prompt_length}, "
                f"耗时: {elapsed_time:.2f}s, 错误: {str(e)}",
                exc_info=True
            )
            raise


# 创建全局实例
ai_service = AIService()
